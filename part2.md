# Part 2: Database Design

## Overview

The goal is to design a database for an inventory management system that supports:
- Multiple companies and warehouses  
- Products stored across different warehouses  
- Inventory tracking and history  
- Supplier relationships  
- Bundled products  

---

## Proposed Schema

### 1. Company
Stores company-level information.

- id (PK)
- name
- created_at

---

### 2. Warehouse
Each company can have multiple warehouses.

- id (PK)
- company_id (FK → Company.id)
- name
- location

---

### 3. Product
Stores product details.

- id (PK)
- company_id (FK → Company.id)
- name
- sku (UNIQUE)
- price (DECIMAL)
- product_type (simple / bundle)
- created_at

---

### 4. Inventory
Tracks product quantity per warehouse.

- id (PK)
- product_id (FK → Product.id)
- warehouse_id (FK → Warehouse.id)
- quantity
- last_updated

**Constraint:**  
UNIQUE(product_id, warehouse_id)

(This ensures one record per product per warehouse)

---

### 5. Inventory Logs
Tracks changes in inventory over time.

- id (PK)
- product_id
- warehouse_id
- change (positive or negative)
- reason (sale / restock / adjustment)
- created_at

---

### 6. Supplier
Stores supplier details.

- id (PK)
- company_id (FK → Company.id)
- name
- contact_email

---

### 7. Product_Supplier
Many-to-many relationship between products and suppliers.

- product_id (FK)
- supplier_id (FK)

**Primary Key:** (product_id, supplier_id)

---

### 8. Bundle Items
Used for products that are bundles of other products.

- bundle_id (FK → Product.id)
- child_product_id (FK → Product.id)
- quantity

---

### 9. Sales
Tracks product sales (used for alerts and analytics).

- id (PK)
- product_id
- warehouse_id
- quantity
- created_at

---

## Design Decisions

### 1. Separate Inventory Table
Inventory is not stored inside Product because:
- A product can exist in multiple warehouses  
- Each warehouse has different stock levels  

---

### 2. Use of Inventory Logs
Instead of only storing current quantity:
- Logs help track history  
- Useful for debugging, auditing, and analytics  

---

### 3. Many-to-Many for Suppliers
A product can have multiple suppliers, and a supplier can provide multiple products.  
This is handled using a join table.

---

### 4. Support for Bundles
Bundles are modeled using a self-referencing table (`Bundle Items`).  
This allows flexibility in defining product combinations.

---

### 5. Use of Constraints
- SKU is unique → avoids duplication  
- (product_id, warehouse_id) unique → avoids duplicate inventory entries  

---

### 6. Indexing (for performance)
Indexes would be added on:
- product_id (Inventory, Sales)  
- warehouse_id  
- created_at (Sales, Inventory Logs)  

This helps with faster queries, especially for reporting and alerts.

---

## Gaps / Questions for Product Team

Some requirements were unclear, so I would clarify:

1. What defines “recent sales activity”? (7 days, 30 days?)  
2. Can a product have multiple suppliers or only one primary supplier?  
3. Should bundles automatically reduce stock of child products?  
4. Are warehouse-to-warehouse transfers required?  
5. Do we need to support backorders?  
6. Should deleted records be permanently removed or soft deleted?  

---

## Summary

The schema is designed to be:
- Scalable (supports multiple warehouses and relationships)  
- Flexible (handles bundles and suppliers)  
- Reliable (ensures data integrity with constraints)  

It balances normalization with practical performance considerations for a real-world system.