Інструкція з запуску та перевірки.

Передумови:
Docker Desktop (Linux containers) або Docker Engine
Python 3.10+
У каталозі завдання є файл main.py (жодних додаткових залежностей/сервісів не потрібно)
За замовчуванням скрипт підключається до mongodb://localhost:27017

2) Підняти MongoDB у Docker

Запустіть локальний інстанс MongoDB (образ mongo:7):
docker run -d --name mongo -p 27017:27017 -v mongo_data:/data/db mongo:7

Перевірте статус:
docker ps

Очікування: контейнер mongo у статусі Up.

Якщо порт 27017 зайнятий, можна використати інший:
docker run -d --name mongo -p 27018:27017 -v mongo_data:/data/db mongo:7

і встановити URI:
PowerShell: $env:MONGODB_URI="mongodb://localhost:27018"
Bash: export MONGODB_URI="mongodb://localhost:27018"

3) Встановити залежності
pip install pymongo python-dotenv

4) Запуск скрипта та перевірки
4.1 Seed (створити/оновити приклади документів)
python main.py seed

Очікування: повідомлення про успішне додавання/актуалізацію прикладів.

4.2 Read — вивести всі документи
python main.py list

Очікування: перелік котів у форматі:

- Barsik | age=3 | features=['...', ...]
- Murchyk | age=2 | features=[...]
- Snezha | age=5 | features=[...]

4.3 Read — пошук за ім’ям (case-insensitive)
python main.py get --name barsik

Очікування: JSON-об’єкт документа кота з іменем barsik/Barsik.

4.4 Update — змінити вік
python main.py set-age --name barsik --age 4

Очікування: повідомлення “Вік оновлено.”, повторний get покаже age: 4.

4.5 Update — додати характеристику (без дублювання)
python main.py add-feature --name barsik --feature "любить рибу"

Очікування: повідомлення “Характеристику додано (або вже існувала).”
Повторний get покаже нову ознаку у масиві features.

4.6 Delete — видалити за ім’ям
python main.py delete --name barsik

Очікування: “Документ видалено.”
Повторний get поверне “Кота не знайдено.”

4.7 Delete — масове очищення колекції
python main.py delete-all --confirm yes

Очікування: кількість видалених документів у виводі.

5) Завершення роботи та прибирання

Зупинити та видалити контейнер + прибрати volume з даними:
docker rm -f mongo
docker volume rm mongo_data

Перевірочний чек-лист (критерії прийняття):
- База/колекція створюється автоматично під час першої вставки (seed), структура документа відповідає вимогам (name, age, features).
- Реалізовано всі операції: Read (list, get), Update (set-age, add-feature), Delete (delete, delete-all).
- Обробка винятків: при недоступній БД або помилках з’єднання скрипт виводить зрозумілі повідомлення і завершує роботу.
- Структурований код: функції розділені за операціями, CLI-команди з аргументами, коментарі/докстрінги присутні.

Troubleshooting:
- Docker не запущений / команда docker не доступна → запустіть Docker Desktop і дочекайтеся “Docker is running”.
- Проблеми підключення PyMongo (timeout/connection refused) → перевірте, що контейнер mongo працює (docker ps), правильний MONGODB_URI, фаєрвол не блокує порт.
- Зайнятий порт 27017 → підніміть на іншому порту (див. розділ 2) і встановіть відповідний MONGODB_URI.
