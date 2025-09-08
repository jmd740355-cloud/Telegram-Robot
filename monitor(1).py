# from config import API_ID, API_HASH
# import asyncio
# from datetime import datetime
# from telethon import TelegramClient
# import pytz
# from database import accounts_collection, users_collection
# from utils.logger import logger
# # from telethon_client import is_session_active

# SESSIONS_DIR = "sessions"


# async def is_session_active(session_name: str, country_code: str) -> bool:
#     import os
#     session_names = f"{session_name.replace('+', '')}"
#     print(f"sessions name {session_names}")
#     session_path = f"{SESSIONS_DIR}/{country_code}/{session_names}.session"

#     print(f"Checking session: {session_path}")
#     if not os.path.exists(session_path):
#         print("❌ Session file does not exist.")
#         return False
#     client = TelegramClient(session_path, API_ID, API_HASH)

#     try:
#         await client.connect()
#         is_authorized = await client.is_user_authorized()
#         await client.disconnect()
#         return is_authorized
#     except Exception as e:
#         print(f"Error checking session {session_name}: {e}")
#         if client.is_connected():
#             await client.disconnect()
#         return False


# async def monitor_pending_verifications(bot):
#     """Periodically checks for accounts ready for verification and notifies users."""
#     while True:
#         now = datetime.now(pytz.utc)
#         now_millis = int(now.timestamp() * 1000)
#         pending_accounts = accounts_collection.find({
#             "status": "pending",
#             "unlock_time": {"$lte": now_millis}
#         })

#         for account in pending_accounts:
#             chat_id = account["chat_id"]
#             owner_id = account["owner_id"]
#             price = account["price"]
#             phone_number = account["phone_number"]

#             try:
#                 if not await is_session_active(phone_number, account["country_code"]):
#                     accounts_collection.update_one(
#                         {"_id": account["_id"]},
#                         {"$set": {"status": "unverified"}}
#                     )
#                     users_collection.update_one(
#                         {"user_id": owner_id},
#                         {
#                             "$inc": {
#                                 "unverified_accounts_count": -1,
#                             }
#                         }
#                     )
#                     return await bot.send_message(
#                         chat_id=chat_id,
#                         text=(
#                             f"⚠️ Session expired for account {phone_number}.\n"
#                             f"No balance has been added."
#                         )
#                     )

#                 await bot.send_message(
#                     chat_id=chat_id,
#                     text=(
#                         f"✅ Verification complete for account: {phone_number}!\n\n"
#                         f"A balance of ${price:.2f} has been added to your account."
#                     )
#                 )

#                 # Update user data
#                 users_collection.update_one(
#                     {"user_id": owner_id},
#                     {
#                         "$inc": {
#                             "verified_accounts_count": 1,
#                             "unverified_accounts_count": -1,
#                             "total_balance": price
#                         }
#                     }
#                 )

#                 # Update account status
#                 accounts_collection.update_one(
#                     {"_id": account["_id"]},
#                     {"$set": {"status": "verified"}}
#                 )
#                 logger.info(
#                     f"Verified account {phone_number} for user {owner_id}")

#             except Exception as e:
#                 logger.error(
#                     f"Error processing verification for {phone_number}: {e}")

#         # Wait for 60 seconds before the next check
#         await asyncio.sleep(60)


from config import API_ID, API_HASH
import asyncio
from datetime import datetime, timedelta
from telethon import TelegramClient
import pytz
from telethon.tl.functions.account import GetAuthorizationsRequest

from database import accounts_collection, users_collection
from utils.logger import logger
import os

SESSIONS_DIR = "sessions"

# --- Function to check if a session is active ---


async def is_session_active(session_name: str, country_code: str) -> bool:
    """Checks if a session file exists and the user is authorized."""
    session_names = f"{session_name.replace('+', '')}"
    session_path = f"{SESSIONS_DIR}/{country_code}/{session_names}.session"

    print(f"Checking session: {session_path}")
    if not os.path.exists(session_path):
        print("❌ Session file does not exist.")
        return False
    client = TelegramClient(session_path, API_ID, API_HASH)

    try:
        await client.connect()
        is_authorized = await client.is_user_authorized()
        await client.disconnect()
        return is_authorized
    except Exception as e:
        logger.error(f"Error checking session {session_name}: {e}")
        if client.is_connected():
            await client.disconnect()
        return False

# --- New function to check and manage duplicate sessions ---


async def get_active_sessions_count(session_name: str, country_code: str) -> int:
    """Gets the total number of active sessions for a Telegram account."""
    session_names = f"{session_name.replace('+', '')}"
    session_path = f"{SESSIONS_DIR}/{country_code}/{session_names}.session"

    print(f"Checking Telegram sessions for: {session_path}")
    if not os.path.exists(session_path):
        print("❌ Session file does not exist.")
        return 0

    client = TelegramClient(session_path, API_ID, API_HASH)

    try:
        await client.connect()
        # Use the Telegram API to get the list of active sessions
        authorizations = await client(GetAuthorizationsRequest())
        await client.disconnect()
        return len(authorizations.authorizations)
    except Exception as e:
        logger.error(
            f"Error checking Telegram sessions for {session_name}: {e}")
        if client.is_connected():
            await client.disconnect()
        return 0


async def monitor_pending_verifications(bot):
    """Periodically checks for accounts ready for verification and notifies users."""
    while True:
        now = datetime.now(pytz.utc)
        now_millis = int(now.timestamp() * 1000)

        pending_accounts = accounts_collection.find({
            "status": "pending",
            "unlock_time": {"$lte": now_millis}
        })

        for account in pending_accounts:
            chat_id = account["chat_id"]
            owner_id = account["owner_id"]
            price = account["price"]
            phone_number = account["phone_number"]

            try:
                # Check the number of active sessions on the Telegram account
                active_sessions_count = await get_active_sessions_count(phone_number, account["country_code"])
                if active_sessions_count > 1:
                    # Case 1: Multiple sessions detected
                    logger.warning(
                        f"Duplicate session detected for {phone_number}. Notifying user."
                    )
                    message = (
                        "⚠️ **Duplicate session detected!**\n\n"
                        f"A session for this number ({phone_number}) is already active.\n"
                        f"You currently have {active_sessions_count} active sessions on this Telegram account.\n"
                        "Please log out from the other device. No balance has been added."
                    )
                    await bot.send_message(chat_id=chat_id, text=message)

                    # Update status to pending again or handle as needed
                    accounts_collection.update_one(
                        {"_id": account["_id"]},
                        {"$set": {"status": "unverified", "unlock_time": int(
                            (now + timedelta(hours=24)).timestamp() * 1000)}}
                    )

                elif active_sessions_count == 1:
                    # Case 2: One active session found, verification is complete
                    await bot.send_message(
                        chat_id=chat_id,
                        text=(
                            f"✅ Verification complete for account: {phone_number}!\n\n"
                            f"A balance of ${price:.2f} has been added to your account."
                        )
                    )

                # Update user data
                users_collection.update_one(
                    {"user_id": owner_id},
                    {
                        "$inc": {
                            "verified_accounts_count": 1,
                            "unverified_accounts_count": -1,
                            "total_balance": price
                        }
                    }
                )

                # Update account status
                accounts_collection.update_one(
                    {"_id": account["_id"]},
                    {"$set": {"status": "verified"}}
                )
                logger.info(
                    f"Verified account {phone_number} for user {owner_id}")

            except Exception as e:
                logger.error(
                    f"Error processing verification for {phone_number}: {e}")

        # Wait for 60 seconds before the next check
        await asyncio.sleep(60)
