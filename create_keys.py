"""Run once: python create_keys.py"""
from api import db, now

KEYS = {"client_key": "MV18202003", "developer_key": "MV18202003TT"}

db["key_tables"].create_index("key", unique=True)
for key_type, key in KEYS.items():
    db["key_tables"].update_one(
        {"key": key},
        {"$set": {"key_type": key_type, "status": 1, "blocked": False,
                  "deletedAt": None, "updatedAt": now()},
         "$setOnInsert": {"usage": 0, "createdAt": now()}},
        upsert=True)
    print(key_type, "saved in", db.name)