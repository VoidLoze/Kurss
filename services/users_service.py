from fastapi import FastAPI

app = FastAPI(title="Users Service", version="1.0.0")

USERS = [
    {"id": 1, "username": "admin", "email": "admin@example.com", "role": "admin"},
    {"id": 2, "username": "user", "email": "user@example.com", "role": "user"},
    {"id": 3, "username": "guest", "email": "guest@example.com", "role": "guest"},
]


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "users-service"}


@app.get("/")
async def list_users() -> dict:
    return {"users": USERS, "count": len(USERS)}


@app.get("/{user_id}")
async def get_user(user_id: int) -> dict:
    for user in USERS:
        if user["id"] == user_id:
            return user
    return {"detail": "User not found"}
