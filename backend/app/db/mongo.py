from pymongo import MongoClient
from backend.app.core.config import settings

client = MongoClient(
    settings.mongo_uri,
    serverSelectionTimeoutMS=3000
)

database = client[settings.mongo_db_name]


def get_database():
    return database


def close_database():
    client.close()
