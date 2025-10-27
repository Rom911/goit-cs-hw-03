# main.py
# pip install pymongo python-dotenv
"""
CRUD для MongoDB (PyMongo) над колекцією 'cats'.

Структура документа:
{
    "_id": ObjectId(...),
    "name": "barsik",
    "age": 3,
    "features": ["ходить в капці", "дає себе гладити", "рудий"]
}

Параметри підключення беруться з:
- змінної оточення MONGODB_URI (наприклад, mongodb://localhost:27017 або mongodb+srv://...),
- за замовчуванням: mongodb://localhost:27017.

Приклади використання:
  python main.py seed
  python main.py list
  python main.py get --name barsik
  python main.py set-age --name barsik --age 4
  python main.py add-feature --name barsik --feature "любить рибу"
  python main.py delete --name barsik
  python main.py delete-all --confirm yes
"""

from __future__ import annotations
import os
import sys
import re
import argparse
from typing import Any, Dict, List, Optional

from pymongo import MongoClient, errors
from bson import ObjectId

# ---------- Налаштування підключення ----------
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("MONGO_DB", "hw03")
COLL_NAME = os.getenv("MONGO_COLL", "cats")


def get_collection():
    """Створює підключення та повертає об’єкт колекції."""
    try:
        client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
        # Легкий "пінг" — виклик кине помилку, якщо недоступно
        client.admin.command("ping")
        db = client[DB_NAME]
        return db[COLL_NAME]
    except errors.PyMongoError as e:
        print(f"❌ Не вдалося підключитися до MongoDB: {e}")
        sys.exit(1)


# ---------- Допоміжне: пошук по імені (case-insensitive) ----------
def _name_filter(name: str) -> Dict[str, Any]:
    return {"name": {"$regex": f"^{re.escape(name)}$", "$options": "i"}}


# ---------- CREATE (опційно через seed) ----------
def seed_example():
    """
    Додає кілька прикладів котів (idempotent — дублікати імен не створює).
    """
    col = get_collection()
    sample = [
        {"name": "Barsik", "age": 3, "features": ["ходить в капці", "дає себе гладити", "рудий"]},
        {"name": "Murchyk", "age": 2, "features": ["любить рибу", "грає з дітьми"]},
        {"name": "Snezha", "age": 5, "features": ["біла", "спокійна"]},
    ]
    try:
        for doc in sample:
            # якщо кіт з таким ім’ям уже є — оновимо вік/фічі
            col.update_one(_name_filter(doc["name"]), {"$setOnInsert": doc}, upsert=True)
        print("✅ Seed: приклади котів додано/актуалізовано.")
    except errors.PyMongoError as e:
        print(f"❌ Помилка при seed: {e}")


# ---------- READ ----------
def list_all() -> List[Dict[str, Any]]:
    """Повертає й друкує всі документи колекції."""
    col = get_collection()
    try:
        docs = list(col.find({}))
        for d in docs:
            print(f"- {d.get('name')} | age={d.get('age')} | features={d.get('features')}")
        if not docs:
            print("Колекція порожня.")
        return docs
    except errors.PyMongoError as e:
        print(f"❌ Помилка при читанні: {e}")
        return []


def get_by_name(name: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    Пошук кота за ім’ям (нечутливий до регістру).
    Якщо name не передано — запропонує ввести з консолі.
    """
    if not name:
        name = input("Введіть ім’я кота: ").strip()
    if not name:
        print("❌ Ім’я не може бути порожнім.")
        return None

    col = get_collection()
    try:
        doc = col.find_one(_name_filter(name))
        if doc:
            print(doc)
        else:
            print("Кота не знайдено.")
        return doc
    except errors.PyMongoError as e:
        print(f"❌ Помилка при пошуку: {e}")
        return None


# ---------- UPDATE ----------
def set_age(name: Optional[str], age: Optional[int]):
    """Оновлює вік кота за ім’ям."""
    if not name:
        name = input("Введіть ім’я кота: ").strip()
    if age is None:
        try:
            age = int(input("Введіть новий вік: ").strip())
        except ValueError:
            print("❌ Вік має бути цілим числом.")
            return

    col = get_collection()
    try:
        res = col.update_one(_name_filter(name), {"$set": {"age": int(age)}})
        if res.matched_count:
            print("✅ Вік оновлено.")
        else:
            print("Кота не знайдено.")
    except errors.PyMongoError as e:
        print(f"❌ Помилка при оновленні віку: {e}")


def add_feature(name: Optional[str], feature: Optional[str]):
    """Додає нову характеристику до списку features за ім’ям (без дублювання)."""
    if not name:
        name = input("Введіть ім’я кота: ").strip()
    if not feature:
        feature = input("Введіть характеристику: ").strip()
    if not feature:
        print("❌ Характеристика не може бути порожньою.")
        return

    col = get_collection()
    try:
        res = col.update_one(_name_filter(name), {"$addToSet": {"features": feature}})
        if res.matched_count:
            print("✅ Характеристику додано (або вже існувала).")
        else:
            print("Кота не знайдено.")
    except errors.PyMongoError as e:
        print(f"❌ Помилка при оновленні характеристик: {e}")


# ---------- DELETE ----------
def delete_by_name(name: Optional[str]):
    """Видаляє документ за ім’ям."""
    if not name:
        name = input("Введіть ім’я кота: ").strip()
    col = get_collection()
    try:
        res = col.delete_one(_name_filter(name))
        if res.deleted_count:
            print("✅ Документ видалено.")
        else:
            print("Кота не знайдено.")
    except errors.PyMongoError as e:
        print(f"❌ Помилка при видаленні: {e}")


def delete_all(confirm: Optional[str]):
    """
    Видаляє всі документи в колекції.
    Потрібне підтвердження: --confirm yes
    """
    if confirm != "yes":
        print("❗ Для видалення всіх документів запустіть: --confirm yes")
        return

    col = get_collection()
    try:
        res = col.delete_many({})
        print(f"✅ Видалено документів: {res.deleted_count}")
    except errors.PyMongoError as e:
        print(f"❌ Помилка при масовому видаленні: {e}")


# ---------- CLI ----------
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="CRUD для MongoDB (PyMongo) — колекція 'cats'")
    sub = p.add_subparsers(dest="cmd")

    sub.add_parser("seed", help="додати приклади котів")

    sub.add_parser("list", help="вивести всі документи")

    gp = sub.add_parser("get", help="знайти кота за ім’ям")
    gp.add_argument("--name")

    sp = sub.add_parser("set-age", help="оновити вік кота за ім’ям")
    sp.add_argument("--name")
    sp.add_argument("--age", type=int)

    af = sub.add_parser("add-feature", help="додати характеристику коту")
    af.add_argument("--name")
    af.add_argument("--feature")

    dp = sub.add_parser("delete", help="видалити кота за ім’ям")
    dp.add_argument("--name")

    da = sub.add_parser("delete-all", help="видалити всі документи")
    da.add_argument("--confirm", choices=["yes"], help="потрібне 'yes'")

    return p


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.cmd == "seed":
        seed_example()
    elif args.cmd == "list":
        list_all()
    elif args.cmd == "get":
        get_by_name(args.name)
    elif args.cmd == "set-age":
        set_age(args.name, args.age)
    elif args.cmd == "add-feature":
        add_feature(args.name, args.feature)
    elif args.cmd == "delete":
        delete_by_name(args.name)
    elif args.cmd == "delete-all":
        delete_all(args.confirm)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
