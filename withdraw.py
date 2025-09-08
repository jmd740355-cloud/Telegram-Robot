from datetime import datetime
import pytz
from collections import Counter
from telegram import Update, ReplyKeyboardRemove
from telegram.ext import ContextTypes, ConversationHandler
from telegram.helpers import escape_markdown
from database import get_user_data, withdraw_collection, users_collection
from config import WITHDRAW_CHANNEL_ID

# Conversation state
CARD_NAME = range(1)


async def withdraw(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Starts the withdrawal process."""
    text = (
        "━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "      💳 *Card Name Request*      \n"
        "━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "📝 *Enter your card name* to proceed with your withdrawal request\.\n\n"
        "🔖 _Examples:_ `TRC 20`, `BEP 20`\n\n"
        "⚠️ *Note:* Only *Leader* cards are supported for withdrawal at this time\.\n\n"
        "🚫 _To cancel the process, type_ */cancel* _at any time\._\n"
    )

    await update.message.reply_text(
        escape_markdown(text, version=2),
        parse_mode="MarkdownV2"
    )
    return CARD_NAME


async def handle_card_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handles receiving the card name and processes the withdrawal request."""
    card_name = update.message.text.strip()
    user_id = update.effective_user.id
    username = update.effective_user.username or "N/A"
    full_name = update.effective_user.full_name
    timestamp = datetime.now(pytz.timezone(
        "Asia/Dhaka")).strftime("%Y/%m/%d - %H:%M:%S")
    user_data = get_user_data(user_id)

    if not user_data or user_data["total_balance"] <= 1:
        await update.message.reply_text(
            escape_markdown("You have no balance to withdraw.", version=2),
            reply_markup=ReplyKeyboardRemove(),
            parse_mode="MarkdownV2"
        )
        return ConversationHandler.END

    # Save to withdraw collection
    withdraw_collection.insert_one({
        "user_id": user_id,
        "card_name": card_name,
        "withdrawal_balance": user_data["total_balance"],
        "request_time": datetime.now(pytz.utc),
        "status": "pending"
    })

    # Reset balance
    users_collection.update_one(
        {"user_id": user_id},
        {"$set": {"total_balance": 0, "verified_accounts_count": 0}}
    )

    # Reply to user
    # reply_text = (
    #     f"✅ *Withdrawal Request Received!*\n\n"
    #     f"💳 You've requested a withdrawal for the *'{card_name}'* card.\n"

    #     f"total account :{user_data["verified_accounts_count"]}"
    #     f"🕵️‍♂️ Our admin team is reviewing your request and will get back to you shortly.\n\n"
    #     f"📌 _Please wait while we process it. Thank you for your patience!_"
    # )
    reply_text = (
        "━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "       💳 *Withdrawal Confirmation*       \n"
        "━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"• 👤 User ID: `{user_id}`\n"
        f"• 🧑 Username: @{username}\n"
        f"• 🪪 Full Name: *{full_name}*\n"
        f"• 💰 Balance: *{user_data['total_balance']}$*\n"
        f"• 🏦 Address: *{card_name}*\n"
        f"• 📊 Total Accounts: *{user_data['verified_accounts_count']}*\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🕒 {timestamp} \n"
        "━━━━━━━━━━━━━━━━━━━━━━━━"
    )

    await update.message.reply_text(
        escape_markdown(reply_text, version=2),
        parse_mode="MarkdownV2",
        reply_markup=ReplyKeyboardRemove()
    )

    # Prepare channel message with escaping
    # List of country codes or names
    # selected_countries = user_data.get("verified_countries", [])
    # country_counts = Counter(selected_countries)
    # total_accounts = len(selected_countries)

    # country_breakdown = ""
    # for country, count in country_counts.items():
    #     country_esc = escape_markdown(country, version=2)
    #     country_breakdown += f"\n   ○ {country_esc}: {count}"

    username_esc = escape_markdown(username, version=2)
    full_name_esc = escape_markdown(full_name, version=2)
    card_name_esc = escape_markdown(card_name, version=2)
    balance_esc = escape_markdown(str(user_data['total_balance']), version=2)
    total_accounts = escape_markdown(
        str(user_data['verified_accounts_count']), version=2)
    timestamp_esc = timestamp.replace("-", r"\-")  # '-' escape

    channel_message = (
        "━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "       💳 *Withdrawal Confirmation*       \n"
        "━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"• 👤 User ID: `{user_id}`\n"
        f"• 🧑 Username: @{username_esc}\n"
        f"• 🪪 Full Name: *{full_name_esc}*\n"
        f"• 💰 Balance: *{balance_esc}$*\n"
        f"• 🏦 Address: *{card_name_esc}*\n"
        f"• 📊 Total Accounts: *{total_accounts}*\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🕒 {timestamp_esc} \n"
        "━━━━━━━━━━━━━━━━━━━━━━━━"
    )

    await context.bot.send_message(
        chat_id=WITHDRAW_CHANNEL_ID,
        text=channel_message,
        parse_mode="MarkdownV2"
    )

    return ConversationHandler.END


# async def handle_card_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
#     """Handles receiving the card name and processes the withdrawal request."""
#     card_name = update.message.text.strip()
#     user_id = update.effective_user.id
#     user_data = get_user_data(user_id)
#     username = update.effective_user.username or "N/A"
#     full_name = update.effective_user.full_name
#     balance_esc = user_data['total_balance']
#     total_account = user_data['verified_accounts_count']
#     timestamp = datetime.now(pytz.timezone(
#         "Asia/Dhaka")).strftime("%Y/%m/%d - %H:%M:%S")

#     if not user_data or user_data["total_balance"] <= 1:
#         await update.message.reply_text(
#             escape_markdown("You have no balance to withdraw.", version=2),
#             reply_markup=ReplyKeyboardRemove(),
#             parse_mode="MarkdownV2"
#         )
#         return ConversationHandler.END

#     # Save to withdraw collection
#     withdraw_collection.insert_one({
#         "user_id": user_id,
#         "card_name": card_name,
#         "withdrawal_balance": user_data["total_balance"],
#         "request_time": datetime.now(pytz.utc),
#         "status": "pending"
#     })

#     # Reset balance
#     users_collection.update_one(
#         {"user_id": user_id},
#         {"$set": {"total_balance": 0, "verified_accounts_count": 0}}
#     )

#     # Reply to user
#     reply_text = (
#         "━━━━━━━━━━━━━━━━━━━━━━━━\n"
#         "         *Withdrawal Confirmation*         \n"
#         "━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
#         f"• User ID: `{user_id}`\n"
#         f"• Username: @{username}\n"
#         f"• FullName: {full_name}\n"
#         f"• Card name: `{card_name}`\n"
#         f"• Balance: *{balance_esc}$*\n"
#         f"• Total Accounts: *{total_account}*"
#         "━━━━━━━━━━━━━━━━━━━━━━━━\n"
#         f"        {timestamp}         \n"
#         "━━━━━━━━━━━━━━━━━━━━━━━━"
#     )
#     await update.message.reply_text(
#         escape_markdown(reply_text, version=2),
#         parse_mode="MarkdownV2",
#         reply_markup=ReplyKeyboardRemove()
#     )

#     # Prepare channel message with escaping
#     # List of country codes or names
#     # username_esc = escape_markdown(username, version=2)
#     # card_name_esc = escape_markdown(card_name, version=2)

#     # timestamp_esc = timestamp.replace("-", r"\-")  # '-' escape

#     # channel_message = (
#     #     "━━━━━━━━━━━━━━━━━━━━━━━━\n"
#     #     "         *Withdrawal Confirmation*         \n"
#     #     "━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
#     #     f"• User ID: `{user_id}`\n"
#     #     f"• Username: @{username}\n"
#     #     f"• FullName: @{full_name}\n"
#     #     f"• Card name: `{card_name}`\n"
#     #     f"• Balance: *{balance_esc}$*\n"
#     #     f"• Total Accounts: *{total_account}*"
#     #     "━━━━━━━━━━━━━━━━━━━━━━━━\n"
#     #     f"        {timestamp}         \n"
#     #     "━━━━━━━━━━━━━━━━━━━━━━━━"
#     # )

#     await context.bot.send_message(
#         chat_id=WITHDRAW_CHANNEL_ID,
#         text="testing withdraw",
#         parse_mode="MarkdownV2"
#     )

#     return ConversationHandler.END
