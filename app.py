from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
from sqlalchemy import func
from decimal import Decimal

app = Flask(__name__)

# Using SQLite for simplicity (can be MySQL in real use)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///stockflow.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -------------------- MODELS --------------------

class Company(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))


class Warehouse(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'))


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    sku = db.Column(db.String(50), unique=True)
    price = db.Column(db.Numeric(10, 2))
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'))


class Inventory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
    warehouse_id = db.Column(db.Integer, db.ForeignKey('warehouse.id'))
    quantity = db.Column(db.Integer)


class Supplier(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    contact_email = db.Column(db.String(100))


class ProductSupplier(db.Model):
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), primary_key=True)
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'), primary_key=True)


class Sales(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer)
    warehouse_id = db.Column(db.Integer)
    quantity = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# -------------------- ROUTES --------------------

@app.route('/')
def home():
    return {"message": "StockFlow API is running"}


# -------- CREATE PRODUCT --------
@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.json

    try:
        # Validate required fields
        for field in ['name', 'sku', 'price']:
            if field not in data:
                return {"error": f"{field} is required"}, 400

        # Validate price
        price = Decimal(str(data['price']))
        if price < 0:
            return {"error": "Price must be positive"}, 400

        # Check SKU uniqueness
        if Product.query.filter_by(sku=data['sku']).first():
            return {"error": "SKU already exists"}, 400

        product = Product(
            name=data['name'],
            sku=data['sku'],
            price=price,
            company_id=data.get('company_id')
        )

        db.session.add(product)
        db.session.flush()

        # Optional inventory
        if 'warehouse_id' in data and 'initial_quantity' in data:
            inventory = Inventory(
                product_id=product.id,
                warehouse_id=data['warehouse_id'],
                quantity=data['initial_quantity']
            )
            db.session.add(inventory)

        db.session.commit()

        return {"message": "Product created", "product_id": product.id}, 201

    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}, 500


# -------- LOW STOCK ALERTS --------
@app.route('/api/companies/<int:company_id>/alerts/low-stock', methods=['GET'])
def low_stock_alerts(company_id):

    RECENT_DAYS = 30

    try:
        recent_sales = db.session.query(
            Sales.product_id,
            Sales.warehouse_id,
            func.sum(Sales.quantity).label('total_sold')
        ).filter(
            Sales.created_at >= datetime.utcnow() - timedelta(days=RECENT_DAYS)
        ).group_by(
            Sales.product_id, Sales.warehouse_id
        ).subquery()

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
            ProductSupplier, Product.id == ProductSupplier.product_id
        ).outerjoin(
            Supplier, Supplier.id == ProductSupplier.supplier_id
        ).filter(
            Product.company_id == company_id
        ).all()

        alerts = []

        for product, inventory, warehouse, supplier, total_sold in results:

            if not total_sold:
                continue

            avg_daily_sales = total_sold / RECENT_DAYS
            if avg_daily_sales == 0:
                continue

            threshold = 20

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

        return {"alerts": alerts, "total_alerts": len(alerts)}, 200

    except Exception as e:
        return {"error": str(e)}, 500


# -------------------- RUN --------------------
if __name__ == '__main__':
    db.create_all()
    app.run(debug=True)