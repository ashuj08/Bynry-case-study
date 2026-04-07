# Part 3: Low Stock Alerts API

## Endpoint

GET /api/companies/{company_id}/alerts/low-stock

---

## Overview

This endpoint returns a list of products that are running low on stock.

It considers:
- Products with recent sales activity  
- Stock levels across multiple warehouses  
- Product-specific thresholds  
- Supplier details for reordering  

---

## Assumptions

Since some requirements were not fully defined, I made the following assumptions:

- “Recent sales” means sales in the last **30 days**  
- Low stock threshold is fixed (e.g., 20) or based on product type  
- A product can have multiple suppliers (returning one for simplicity)  
- Inventory is tracked per warehouse  

---

## Approach

1. Get recent sales data (last 30 days)  
2. Calculate total sales per product per warehouse  
3. Compute average daily sales  
4. Compare current stock with threshold  
5. Estimate days until stockout  
6. Include supplier details  

---

## Implementation

```python
from datetime import datetime, timedelta
from sqlalchemy import func

@app.route('/api/companies/<int:company_id>/alerts/low-stock', methods=['GET'])
def low_stock_alerts(company_id):

    RECENT_DAYS = 30

    try:
        # Subquery: recent sales
        recent_sales = db.session.query(
            Sales.product_id,
            Sales.warehouse_id,
            func.sum(Sales.quantity).label('total_sold')
        ).filter(
            Sales.created_at >= datetime.utcnow() - timedelta(days=RECENT_DAYS)
        ).group_by(
            Sales.product_id, Sales.warehouse_id
        ).subquery()

        # Main query
        results = db.session.query(
            Product,
            Inventory,
            Warehouse,
            Supplier,
            recent_sales.c.total_sold
        ).join(
            Inventory, Product.id == Inventory.product_id
        ).join(
            Warehouse, Warehouse.id == Inventory.warehouse_id
        ).outerjoin(
            recent_sales,
            (recent_sales.c.product_id == Product.id) &
            (recent_sales.c.warehouse_id == Warehouse.id)
        ).outerjoin(
            Product_Supplier, Product.id == Product_Supplier.product_id
        ).outerjoin(
            Supplier, Supplier.id == Product_Supplier.supplier_id
        ).filter(
            Product.company_id == company_id
        ).all()

        alerts = []

        for product, inventory, warehouse, supplier, total_sold in results:

            # Skip products with no recent sales
            if not total_sold:
                continue

            avg_daily_sales = total_sold / RECENT_DAYS

            if avg_daily_sales == 0:
                continue

            threshold = 20  # assumed

            if inventory.quantity < threshold:
                days_until_stockout = int(inventory.quantity / avg_daily_sales)

                alerts.append({
                    "product_id": product.id,
                    "product_name": product.name,
                    "sku": product.sku,
                    "warehouse_id": warehouse.id,
                    "warehouse_name": warehouse.name,
                    "current_stock": inventory.quantity,
                    "threshold": threshold,
                    "days_until_stockout": days_until_stockout,
                    "supplier": {
                        "id": supplier.id if supplier else None,
                        "name": supplier.name if supplier else None,
                        "contact_email": supplier.contact_email if supplier else None
                    }
                })

        return {
            "alerts": alerts,
            "total_alerts": len(alerts)
        }, 200

    except Exception as e:
        return {"error": str(e)}, 500