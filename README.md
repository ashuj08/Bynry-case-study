# Bynry Case Study – StockFlow Backend

This repository contains my solution to a backend case study based on **StockFlow**, a B2B inventory management platform.

The goal was to design and implement backend components for managing products, warehouses, and suppliers, while handling real-world scenarios like multi-warehouse inventory and low-stock alerts.

---

## Overview

StockFlow is designed to help businesses:
- Track products across multiple warehouses  
- Manage supplier relationships  
- Monitor inventory levels  
- Get alerts when stock is running low  

---

## Project Structure

- [Part 1: Code Review & Debugging](part1.md)  
- [Part 2: Database Design](part2.md)  
- [Part 3: API Implementation](part3.md)  
- `app.py` – Sample API implementation  
- `requirements.txt` – Dependencies  

---

## Tech Stack

- Python (Flask)  
- SQLAlchemy  
- MySQL (assumed)  

---

## What I Focused On

While working on this case study, I mainly focused on:

- Writing code that avoids inconsistent data (using proper transactions)  
- Designing a database that can scale and handle multiple warehouses  
- Keeping the logic close to real-world use cases  
- Handling edge cases instead of assuming everything is perfect  

---

## Assumptions I Made

Since some requirements were intentionally incomplete, I made a few assumptions:

- “Recent sales” means activity in the last 30 days  
- A product can have more than one supplier  
- Inventory is tracked per warehouse  
- Low-stock thresholds can vary by product type  
- Bundled products are mapped to individual products  

---

## Challenges I Considered

Some things I paid attention to while designing:

- Avoiding partial data writes (especially during product creation)  
- Making sure queries remain efficient as data grows  
- Handling missing or invalid inputs gracefully  
- Designing for flexibility since requirements can evolve  

---

## What I Would Improve With More Time

- Add authentication and role-based access  
- Use caching to improve performance  
- Optimize database queries further  
- Add background jobs for alerts  
- Include proper API documentation  

---

## Author

Ashlesha Jadhav

---

## Note

This project focuses on backend design, problem-solving approach, and handling incomplete requirements in a practical way.