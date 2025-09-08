from pymongo import MongoClient
from datetime import datetime
import pytz
from config import MONGO_URI
from utils.logger import logger

try:
    client = MongoClient(MONGO_URI)
    db = client["telegram_bot_db"]
    users_collection = db["users"]
    accounts_collection = db["accounts"]
    capacity_collection = db["capacity"]
    admin2fa_collection = db["admin2fa"]
    withdraw_collection = db["withdrawals"]
    logger.info("MongoDB successfully connected.")
except Exception as e:
    logger.error(f"Failed to connect to MongoDB: {e}")
    exit()


def get_user_data(user_id: int):
    """Fetches user data from the database."""
    return users_collection.find_one({"user_id": user_id})


def update_capacity_info(country_code: str, capacity: int, price: float, unlock_time: int):
    return capacity_collection.update_one(
        {"country_code": country_code},
        {"$set": {
            "capacity": capacity,
            "price": price,
            "unlock_time": unlock_time
        }}
    )


def insert_capacity_info(country_code: str, capacity: int, price: float, unlock_time: int):
    return capacity_collection.insert_one({
        "country_code": country_code,
        "capacity": capacity,
        "price": price,
        "unlock_time": unlock_time
    })


def get_capacity_data():

    return list(capacity_collection.find())


def get_current_2fa():
    return admin2fa_collection.find_one()


def set_2fa_password(password: int):
    return admin2fa_collection.update_one(
        {},  # empty filter মানে কালেকশনের সেই একটাই অবজেক্ট
        {"$set": {"2fa": password}},
        upsert=True
    )


def update_2fa_password(new_password: int):
    return admin2fa_collection.update_one({}, {"$set": {"2fa": new_password}})


def update_capacity_decrement(country_code: int):
    return capacity_collection.update_one(
        {"country_code": country_code},
        {"$inc": {"capacity": -1}}
    )


def create_user_data(user_id: int):
    """Creates a new user entry in the database."""
    user_data = {
        "user_id": user_id,
        "total_balance": 0.0,
        "verified_accounts_count": 0,
        "unverified_accounts_count": 0,
        "join_date": datetime.now(pytz.utc)
    }
    users_collection.insert_one(user_data)
    return user_data


def add_user_balance(user_id: int, amount: float):
    """Adds amount to user's balance."""
    users_collection.update_one(
        {"user_id": user_id},
        {"$inc": {"total_balance": amount}}
    )
