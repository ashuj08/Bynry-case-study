# Part 1: Code Review & Debugging

## Given Code

The provided API endpoint creates a product and initializes its inventory.

---

## Issues Identified

### 1. No Input Validation
The code directly accesses fields like `data['name']`, `data['sku']`, etc. without checking if they exist.

*Why this is a problem:* 
If any field is missing, the API will crash with a runtime error.

---

### 2. SKU Uniqueness Not Enforced
There is no check to ensure that the SKU is unique.

*Why this is a problem:* 
Duplicate SKUs can lead to confusion and incorrect inventory tracking across the system.

---

### 3. Multiple Database Commits
The code commits the product and inventory separately.

*Why this is a problem:*  
If product creation succeeds but inventory creation fails, the database ends up in an inconsistent state.

---

### 4. No Error Handling or Rollback
There is no `try-catch` block or rollback mechanism.

*Why this is a problem:*  
If something fails, partial data may remain in the database and debugging becomes difficult.

---

### 5. Incorrect Data Modeling (Product tied to one warehouse)
The product includes `warehouse_id`.

*Why this is a problem:*  
Products should exist independently and can be stored in multiple warehouses.

---

### 6. Price Handling
Price is taken directly without validation or type handling.

*Why this is a problem:*  
This can lead to incorrect values or precision issues.

---

### 7. Assumes Optional Fields Are Always Present
Fields like `initial_quantity` are used without checking.

*Why this is a problem:*  
The API may crash if optional fields are not provided.

---

### 8. No Validation of Warehouse
The code does not check if the provided `warehouse_id` exists.

*Why this is a problem:*  
This can lead to invalid or broken references in the database.

---

## Corrected Version

```python
from decimal import Decimal
from flask import request
from sqlalchemy.exc import IntegrityError

@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.json

    try:
        # Validate required fields
        required_fields = ['name', 'sku', 'price']
        for field in required_fields:
            if field not in data:
                return {"error": f"{field} is required"}, 400

        # Validate price
        try:
            price = Decimal(str(data['price']))
            if price < 0:
                return {"error": "Price must be positive"}, 400
        except:
            return {"error": "Invalid price"}, 400

        # Check SKU uniqueness
        existing = Product.query.filter_by(sku=data['sku']).first()
        if existing:
            return {"error": "SKU already exists"}, 400

        # Create product (without warehouse_id)
        product = Product(
            name=data['name'],
            sku=data['sku'],
            price=price
        )

        db.session.add(product)
        db.session.flush()

        # Optional inventory creation
        if 'warehouse_id' in data and 'initial_quantity' in data:
            warehouse = Warehouse.query.get(data['warehouse_id'])
            if not warehouse:
                return {"error": "Invalid warehouse_id"}, 400

            inventory = Inventory(
                product_id=product.id,
                warehouse_id=data['warehouse_id'],
                quantity=data.get('initial_quantity', 0)
            )

            db.session.add(inventory)

        db.session.commit()

        return {
            "message": "Product created",
            "product_id": product.id
        }, 201

    except IntegrityError:
        db.session.rollback()
        return {"error": "Database error"}, 500

    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}, 500