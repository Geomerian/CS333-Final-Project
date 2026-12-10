import os

os.environ["DATABASE_URL"] = (
    "postgresql+psycopg2://test:test@localhost:5432/test_db"
)