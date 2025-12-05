import os
from sqlalchemy import create_engine, text

# Uses DATABASE_URL if set; otherwise uses the repo sqlite dev file
db_url = os.getenv("DATABASE_URL", "sqlite:///./backend/dev.db")
engine = create_engine(db_url, future=True)

create_sql = """
CREATE TABLE IF NOT EXISTS "user" (
  id VARCHAR PRIMARY KEY,
  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

with engine.begin() as conn:
    conn.execute(text(create_sql))

print('Created/verified table "user" on', db_url)