# seed.py
# pip install faker psycopg2-binary
import os, random
import psycopg2
from faker import Faker

PGHOST = os.getenv("PGHOST", "localhost")     # якщо Docker Compose — 'db'
PGPORT = int(os.getenv("PGPORT", "5432"))
PGUSER = os.getenv("PGUSER", "postgres")
PGPASSWORD = os.getenv("PGPASSWORD", "567234")
PGDATABASE = os.getenv("PGDATABASE", "hw02")

DSN = f"host={PGHOST} port={PGPORT} dbname={PGDATABASE} user={PGUSER} password={PGPASSWORD}"

fake = Faker()
fake_uniq = set()

USERS_N = 20       # скільки користувачів
TASKS_N = 60       # скільки завдань

def unique_email():
    while True:
        e = fake.unique.email()
        if e not in fake_uniq:
            fake_uniq.add(e)
            return e

with psycopg2.connect(DSN) as conn:
    with conn.cursor() as cur:
        # Користувачі
        cur.execute("DELETE FROM tasks;")   # чистимо для повторних запусків
        cur.execute("DELETE FROM users;")
        users = [(fake.name(), unique_email()) for _ in range(USERS_N)]
        cur.executemany("INSERT INTO users(fullname, email) VALUES (%s, %s);", users)

        # ID користувачів та статусів
        cur.execute("SELECT id FROM users;")
        user_ids = [r[0] for r in cur.fetchall()]

        cur.execute("SELECT id, name FROM status;")
        statuses = cur.fetchall()
        status_ids = [r[0] for r in statuses]

        # Завдання
        tasks = []
        for _ in range(TASKS_N):
            title = fake.sentence(nb_words=4).rstrip(".")
            # інколи опис відсутній (для запиту про пусті описи)
            description = fake.paragraph() if random.random() > 0.2 else None
            status_id = random.choice(status_ids)
            user_id = random.choice(user_ids)
            tasks.append((title, description, status_id, user_id))

        cur.executemany(
            "INSERT INTO tasks(title, description, status_id, user_id) VALUES (%s, %s, %s, %s);",
            tasks,
        )

    conn.commit()

print("✅ Seed completed: users & tasks inserted.")
