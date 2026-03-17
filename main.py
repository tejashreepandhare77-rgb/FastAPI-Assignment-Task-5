from fastapi import FastAPI, Query
from typing import Optional

app = FastAPI()

# Sample Data: Products
products = [
    {"id": 1, "name": "Wireless Mouse", "price": 499, "category": "Electronics"},
    {"id": 2, "name": "Notebook", "price": 99, "category": "Stationery"},
    {"id": 3, "name": "USB Hub", "price": 799, "category": "Electronics"},
    {"id": 4, "name": "Pen Set", "price": 49, "category": "Stationery"},
]

# Sample Data: Orders (Add 2-3 manually via POST or use this list)
orders = []

# --- EXISTING ENDPOINTS (Q1, Q2, Q3) ---

@app.get("/products/search")
def search_products(keyword: str):
    # Case-insensitive search using 'in'
    results = [p for p in products if keyword.lower() in p['name'].lower()]
    if not results:
        return {"message": f"No products found for: {keyword}"}
    return {"total_found": len(results), "products": results}

@app.get("/products/sort")
def sort_products(sort_by: str = "price", order: str = "asc"):
    if sort_by not in ["price", "name"]:
        return {"error": "sort_by must be 'price' or 'name'"}
    
    is_reverse = (order == "desc")
    sorted_products = sorted(products, key=lambda p: p[sort_by], reverse=is_reverse)
    return {"sort_by": sort_by, "order": order, "products": sorted_products}

@app.get("/products/page")
def get_products_paged(page: int = 1, limit: int = 2):
    start = (page - 1) * limit
    total_pages = -(-len(products) // limit) # Ceiling division formula
    return {
        "page": page,
        "limit": limit,
        "total_pages": total_pages,
        "products": products[start : start + limit]
    }

# --- NEW ASSIGNMENT ENDPOINTS (Q4, Q5, Q6) ---

# Q4: Search Orders by Customer Name
@app.get("/orders/search")
def search_orders(customer_name: str = Query(...)):
    results = [
        o for o in orders 
        if customer_name.lower() in o['customer_name'].lower()
    ]
    if not results:
        return {"message": f"No orders found for: {customer_name}"}
    return {"customer_name": customer_name, "total_found": len(results), "orders": results}

# Q5: Sort by Category (A-Z) then Price (Cheapest First)
@app.get("/products/sort-by-category")
def sort_by_category():
    # Sorts by category first, then price within that category
    result = sorted(products, key=lambda p: (p['category'], p['price']))
    return {"products": result, "total": len(result)}

# Q6: Combine Search, Sort, and Paginate
@app.get("/products/browse")
def browse_products(
    keyword: Optional[str] = Query(None),
    sort_by: str = Query("price"),
    order: str = Query("asc"),
    page: int = Query(1, ge=1),
    limit: int = Query(4, ge=1, le=20),
):
    # Step 1: Filter
    result = products
    if keyword:
        result = [p for p in result if keyword.lower() in p['name'].lower()]

    # Step 2: Sort
    if sort_by in ["price", "name"]:
        result = sorted(result, key=lambda p: p[sort_by], reverse=(order == "desc"))

    # Step 3: Paginate
    total = len(result)
    start = (page - 1) * limit
    paged_data = result[start : start + limit]

    return {
        "keyword": keyword,
        "sort_settings": {"sort_by": sort_by, "order": order},
        "pagination": {
            "page": page,
            "limit": limit,
            "total_found": total,
            "total_pages": -(-total // limit)
        },
        "products": paged_data,
    }

# POST endpoint to help you add order data for testing Q4
@app.post("/orders")
def create_order(customer_name: str, product_id: int):
    new_order = {
        "order_id": len(orders) + 1,
        "customer_name": customer_name,
        "product_id": product_id
    }
    orders.append(new_order)
    return new_order

# Placeholder for existing path parameter endpoint
@app.get("/products/{product_id}")
def get_product(product_id: int):
    product = next((p for p in products if p["id"] == product_id), None)
    return product if product else {"error": "Product not found"}