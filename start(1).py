from telegram import Update
from telegram.ext import ContextTypes
from database import get_user_data, create_user_data
from config import REQUIRED_CHANNEL
from utils.check_membership import is_user_joined
from handlers.auth_flow import PHONE  # Conversation state for phone


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat_id = update.effective_chat.id

    # Check if the user has joined the required channel
    joined = await is_user_joined(context.bot, user.id, REQUIRED_CHANNEL)
    if not joined:
        await context.bot.send_message(
            chat_id=chat_id,
            text=(
                f"❗️You must join our channel before using the bot:\n\n"
                f"{REQUIRED_CHANNEL}\n\n"
                "Please join the channel and then send /start again."
            )
        )
        return

    # Get or create user data from the database
    user_data = get_user_data(user.id)
    if not user_data:
        user_data = create_user_data(user.id)

    # Send welcome message
    welcome_message = (
        "🎉 Welcome to the Robot!\n\n"
        "We're glad to have you here! Please enter your phone number starting with the country code.\n"
        "Example: +8801234567890\n\n"
        f"🆔 **Your User ID**: `{user_data['user_id']}`"
    )

    await context.bot.send_message(chat_id=chat_id, text=welcome_message, parse_mode="Markdown")
    return PHONE
