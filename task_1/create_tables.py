# create_tables.py
# pip install psycopg2-binary
import os
import psycopg2
from psycopg2.extras import execute_batch

# Параметри підключення беремо з env або ставимо дефолт
PGHOST = os.getenv("PGHOST", "localhost")     # якщо в Docker Compose — постав 'db'
PGPORT = int(os.getenv("PGPORT", "5432"))
PGUSER = os.getenv("PGUSER", "postgres")
PGPASSWORD = os.getenv("PGPASSWORD", "567234")
PGDATABASE = os.getenv("PGDATABASE", "hw02")

DSN = f"host={PGHOST} port={PGPORT} dbname={PGDATABASE} user={PGUSER} password={PGPASSWORD}"

DDL = """
-- Створюємо таблиці

CREATE TABLE IF NOT EXISTS users (
    id       SERIAL PRIMARY KEY,
    fullname VARCHAR(100) NOT NULL,
    email    VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS status (
    id   SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS tasks (
    id          SERIAL PRIMARY KEY,
    title       VARCHAR(100) NOT NULL,
    description TEXT,
    status_id   INTEGER NOT NULL REFERENCES status(id) ON DELETE RESTRICT,
    user_id     INTEGER NOT NULL REFERENCES users(id)  ON DELETE CASCADE
);

-- Індекси для пришвидшення JOIN/фільтрації
CREATE INDEX IF NOT EXISTS idx_tasks_status   ON tasks(status_id);
CREATE INDEX IF NOT EXISTS idx_tasks_user     ON tasks(user_id);
"""

SEED_STATUSES = [("new",), ("in progress",), ("completed",)]

with psycopg2.connect(DSN) as conn:
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute(DDL)
        execute_batch(
            cur,
            "INSERT INTO status(name) VALUES (%s) ON CONFLICT (name) DO NOTHING;",
            SEED_STATUSES,
        )

print("✅ Tables created and base statuses inserted.")
