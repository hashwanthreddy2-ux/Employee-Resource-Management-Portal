"""Application configuration; credentials are supplied through the environment."""
import os
from sqlalchemy.engine import URL


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or URL.create(
        "mysql+pymysql",
        username=os.environ.get("DB_USERNAME", "employee_portal"),
        password=os.environ.get("DB_PASSWORD", ""),
        host=os.environ.get("DB_HOST", "localhost"),
        port=int(os.environ.get("DB_PORT", "3306")),
        database=os.environ.get("DB_NAME", "employee_portal"),
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    ENABLE_API = os.environ.get("ENABLE_API", "false").lower() == "true"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
