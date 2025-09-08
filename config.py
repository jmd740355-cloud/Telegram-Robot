import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
# from database import get_current_2fa
import pytz

# .env ফাইল থেকে environment variables লোড করুন
load_dotenv()

# print(get_current_2fa())
# MongoDB Configuration
MONGO_URI = os.getenv("MONGO_URI")

# Telegram Bot Configuration
BOT_TOKEN = os.getenv("BOT_TOKEN")  # .env ফাইল থেকে পড়বে
API_ID = int(os.getenv("API_ID")) if os.getenv("API_ID") else None
API_HASH = os.getenv("API_HASH")

# Admin and Security Configuration
ADMIN_ID = int(os.getenv("ADMIN_ID")) if os.getenv("ADMIN_ID") else None
TWO_FA_PASSWORD = os.getenv("TWO_FA_PASSWORD")
# Directories (যদি session ফোল্ডার না থাকে তবে তৈরি করবে)
SESSIONS_DIR = "sessions"
os.makedirs(SESSIONS_DIR, exist_ok=True)
REQUIRED_CHANNEL = "@JB_TEAMRECHIVERBOTUPTED"
WITHDRAW_CHANNEL_ID = -1002674687717  # আপনার চ্যানেলের আইডি এখানে দিন

# Country-wise Pricing, Flags, Unlock Time
countries_data = [
    {
        "country": "BD",
        "price": 0.30,
        "country_code": "+880",
        "capacity": 100,
        "unlock_time": datetime.now(pytz.utc) + timedelta(minutes=2),
        "country_imogi": "🇧🇩"
    },
    {
        "country": "USA",
        "country_code": "+1",
        "price": 0.18,
        "capacity": 1,
        "unlock_time": datetime.now(pytz.utc) + timedelta(hours=2),
        "country_imogi": "🇺🇸"
    },
    {
        "country": "Algeria",
        "country_code": "+213",
        "price": 0.45,
        "capacity": 100,
        "unlock_time": datetime.now(pytz.utc) + timedelta(hours=2),
        "country_imogi": "🇩🇿"
    },
    {
        "country": "India",
        "country_code": "+91",
        "price": 0.38,
        "capacity": 100,
        "unlock_time": datetime.now(pytz.utc) + timedelta(hours=2),
        "country_imogi": "🇮🇳"
    },
    {
        "country": "UK",
        "country_code": "+44",
        "price": 1,
        "capacity": 100,
        "unlock_time": datetime.now(pytz.utc) + timedelta(hours=2),
        "country_imogi": "🇬🇧"
    },
    {
        "country": "Colombia",
        "country_code": "+57",
        "price": 0.28,
        "capacity": 100,
        "unlock_time": datetime.now(pytz.utc) + timedelta(hours=2),
        "country_imogi": "🇨🇴"
    }
]
