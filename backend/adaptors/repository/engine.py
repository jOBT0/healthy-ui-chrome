from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from settings import BigBoxConfig

config = BigBoxConfig()

DATABASE_URL = config.postgresql_connection_string
engine = create_engine(DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
