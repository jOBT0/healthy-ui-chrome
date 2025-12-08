from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

# POSTGRESQL_USER=myuser
# POSTGRESQL_PASSWORD=mypassword
# POSTGRESQL_HOST=localhost
# POSTGRESQL_PORT=5433
# POSTGRESQL_HOST_DOCKER=postgres
# POSTGRESQL_DB=mydb

def postgresql_connection_string() -> str:
    host = os.getenv("POSTGRESQL_HOST", 'localhost')
    port = os.getenv("POSTGRESQL_PORT", '5433')

    user = os.getenv("POSTGRESQL_USER", 'myuser')
    password = os.getenv("POSTGRESQL_PASSWORD", 'mypassword')
    db = os.getenv("POSTGRESQL_DB", 'mydb')

    connection_string = f"postgresql+psycopg://{user}:{password}@{host}:{port}/{db}"
    return connection_string

DATABASE_URL = postgresql_connection_string()
engine = create_engine(DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
