from fastapi import FastAPI

app = FastAPI(title="Products Service", version="1.0.0")

PRODUCTS = [
    {"id": 1, "name": "Laptop", "price": 89990, "category": "electronics"},
    {"id": 2, "name": "Keyboard", "price": 4990, "category": "electronics"},
    {"id": 3, "name": "Desk Chair", "price": 15990, "category": "furniture"},
]


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "products-service"}


@app.get("/")
async def list_products() -> dict:
    return {"products": PRODUCTS, "count": len(PRODUCTS)}


@app.get("/{product_id}")
async def get_product(product_id: int) -> dict:
    for product in PRODUCTS:
        if product["id"] == product_id:
            return product
    return {"detail": "Product not found"}
