Інструкція з запуску та перевірки.

Передумови:
Встановлено Docker Desktop (Linux containers)
Python 3.10+ (для локальних скриптів)
Папка: task_1/ містить:
docker-compose.yml, create_tables.py, seed.py, queries.sql

1) Запуск PostgreSQL через Docker

В терміналі з каталогу task_1:
docker compose up -d db
docker compose ps

Очікування: сервіс db запущений. Порт проброшено на localhost:5432.
(У compose ім’я БД — hw02, користувач postgres, пароль 567234.)

2) Створення таблиць і наповнення даними

Встановити залежності та запустити скрипти (локально з хоста):
pip install --quiet psycopg2-binary faker

# параметри з дефолтами вже зашиті в скриптах:
# host=localhost, port=5432, db=hw02, user=postgres, password=567234

Далі запуск:
python create_tables.py
python seed.py

Очікування в консолі:
Tables created and base statuses inserted.
Seed completed: users & tasks inserted.

3) Швидка перевірка на рівні схем:
docker compose exec -T db psql -U postgres -d hw02 -c "\dt"

Очікування: три таблиці users, status, tasks.

4) Перевірка обмежень і зв’язків

Опис таблиць (UNIQUE/FOREIGN KEY/ON DELETE CASCADE):
docker compose exec -T db psql -U postgres -d hw02 -c "\d users"
docker compose exec -T db psql -U postgres -d hw02 -c "\d status"
docker compose exec -T db psql -U postgres -d hw02 -c "\d tasks"

Очікування:
users.email — UNIQUE
status.name — UNIQUE
tasks.user_id → users(id) ON DELETE CASCADE
tasks.status_id → status(id)

Перевірка UNIQUE (падає з помилкою):
# дубль статусу
docker compose exec -T db psql -U postgres -d hw02 -c \
  "INSERT INTO status(name) VALUES ('new');"
# дубль email
docker compose exec -T db psql -U postgres -d hw02 -c \
  "INSERT INTO users(fullname,email) VALUES ('Dup', (SELECT email FROM users LIMIT 1));"

Перевірка каскаду:
# знайти користувача з задачами
docker compose exec -T db psql -U postgres -d hw02 -c \
  "SELECT user_id, COUNT(*) FROM tasks GROUP BY user_id ORDER BY 2 DESC LIMIT 1;"

# підставити X з попереднього рядка:
docker compose exec -T db psql -U postgres -d hw02 -c "DELETE FROM users WHERE id = X;"
docker compose exec -T db psql -U postgres -d hw02 -c "SELECT COUNT(*) FROM tasks WHERE user_id = X;"

Очікування: COUNT = 0 (задачі видалені каскадно).

5) Виконання всіх SQL-запитів з файлу:
docker compose exec -T db psql -U postgres -d hw02 -f - < queries.sql

Запити покривають:
вибірки за користувачем/статусом/доменною частиною email
INSERT/UPDATE/DELETE
користувачі без задач
незавершені задачі
групування: кількість задач по статусах, кількість задач на користувача
задачі без опису
JOIN-и (користувачі + задачі у статусі in progress)

6) Зупинка середовища:
docker compose down
# або повністю з очищенням даних:
# docker compose down -v

Очікуваний результат:
Таблиці створені згідно вимог
users.email та status.name — UNIQUE
Видалення користувача → його задачі видаляються (ON DELETE CASCADE)
seed.py заповнює користувачів/задачі (Faker)
Команди з queries.sql виконуються без помилок і повертають логічні дані