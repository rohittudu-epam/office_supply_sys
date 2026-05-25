import os

DATABASE_URL_AUTH = os.getenv("DATABASE_URL_AUTH", "postgresql://postgres:postgres@localhost:5432/auth_db")
DATABASE_URL_REQUEST = os.getenv("DATABASE_URL_REQUEST", "postgresql://postgres:postgres@localhost:5432/request_db")
DATABASE_URL_INVENTORY = os.getenv("DATABASE_URL_INVENTORY", "postgresql://postgres:postgres@localhost:5432/inventory_db")
DATABASE_URL_HISTORY = os.getenv("DATABASE_URL_HISTORY", "postgresql://postgres:postgres@localhost:5432/history_db")

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")

JWT_SECRET = os.getenv("JWT_SECRET", "change-me-in-production-use-a-long-random-string")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7
