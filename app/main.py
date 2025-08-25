from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic_settings import BaseSettings
from .database import Base, engine, get_db
from .models import User
from .auth import get_password_hash

from .routers import phones, platforms, users
from fastapi.openapi.utils import get_openapi  # ✅ import here

class Settings(BaseSettings):
    class Config:
        env_file = ".env"

app = FastAPI(title="Refurbished Phone Selling API", version="1.0.0")

# ✅ Custom Swagger config for BearerAuth
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT"
        }
    }
    openapi_schema["security"] = [{"BearerAuth": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

# CORS (allow local dev clients)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables & seed admin
@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    db = next(get_db())
    if not db.query(User).filter(User.username == "admin").first():
        admin = User(username="admin", password_hash=get_password_hash("admin123"), is_admin=True)
        db.add(admin); db.commit()

app.include_router(users.router)
app.include_router(phones.router)
app.include_router(platforms.router)

@app.get("/", tags=["root"])
def root():
    return {"ok": True, "message": "See /docs for the interactive demo."}
