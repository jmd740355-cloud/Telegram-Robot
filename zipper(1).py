import os
import zipfile
from telegram import Update
from telegram.ext import ContextTypes
from io import BytesIO

from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.errors import (
    SessionPasswordNeededError,
    FloodWaitError,
    AuthKeyError,
    PhoneCodeInvalidError,
    UserDeactivatedBanError,
    UserDeactivatedError,
    UserMigrateError,
)

from handlers.account import BLOCKED_USER_IDS
from config import API_ID, API_HASH


async def is_valid_session(session_path: str) -> bool:
    try:
        client = TelegramClient(session_path, API_ID, API_HASH)
        await client.connect()
        if not await client.is_user_authorized():
            await client.disconnect()
            return False
        await client.disconnect()
        return True
    except (AuthKeyError, PhoneCodeInvalidError, UserDeactivatedBanError,
            UserDeactivatedError, FloodWaitError, UserMigrateError):
        return False
    except Exception:
        return False


async def download_sessions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    # 🚫 Silently ignore users not in admin list
    if user_id not in BLOCKED_USER_IDS:
        return

    # ✅ Proceed for allowed users
    if len(context.args) == 0:
        await update.message.reply_text("Please provide a country code. Example: /download_sessions +880")
        return

    country_code = context.args[0].lower()
    session_dir = f"sessions/{country_code}"

    if not os.path.exists(session_dir):
        await update.message.reply_text(f"No session folder found for: {country_code}")
        return

    zip_buffer = BytesIO()
    valid_count = 0

    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(session_dir):
            for file in files:
                file_path = os.path.join(root, file)

                # Check validity
                if await is_valid_session(file_path):
                    arcname = os.path.relpath(file_path, session_dir)
                    zipf.write(file_path, arcname)
                    valid_count += 1

    if valid_count == 0:
        await update.message.reply_text("❌ No valid sessions found to download.")
        return

    zip_buffer.seek(0)
    await update.message.reply_document(
        document=zip_buffer,
        filename=f"{country_code}_valid_sessions.zip",
        caption=f"✅ {valid_count} valid {country_code.upper()} sessions"
    )
