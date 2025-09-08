from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes, ConversationHandler
from handlers.withdraw import CARD_NAME  # CARD_NAME state ইম্পোর্ট করুন
from telegram.helpers import escape_markdown


from telegram.constants import ParseMode
from handlers.withdraw import withdraw
from database import get_user_data
# from utils.zipper import zip_sessions

BLOCKED_USER_IDS = [7817905650, 6602181033, 7265083371]


async def account(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Displays the user's account information."""
    user_id = update.effective_user.id
    user_data = get_user_data(user_id)
    if not user_data:
        await update.message.reply_text("You don't have an account yet. Use /start to begin.")
        return
    print(user_data)
    join_date_str = user_data["join_date"].strftime('%Y-%m-%d %H:%M:%S UTC')
    account_info = f"""
╭━━━✨ **Account Summary** ✨━━━╮
🆔 **User ID**: `{user_id}`
🔐 **Verified**: `{user_data["verified_accounts_count"]}` ✅
🕵️‍♂️ **Unverified**: `{user_data["unverified_accounts_count"]}` ❌
💰 **Balance**: `$ {user_data["total_balance"]:.2f}`
📆 **Joined On**: `{join_date_str}`
╰━━━━━━━━━━━━━━━━━━━━━━━╯
"""
    keyboard = InlineKeyboardMarkup(
        [[InlineKeyboardButton("💸 Withdraw", callback_data="withdraw_request")]])
    await update.message.reply_text(account_info, reply_markup=keyboard, parse_mode='Markdown')


# -> int রিটার্ন টাইপ
async def withdraw_button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Starts the withdrawal process via button."""
    query = update.callback_query
    # await query.answer()

    user_id = query.from_user.id
    user_data = get_user_data(user_id)

    if not user_data or user_data.get("total_balance", 0) < 1:
        await query.answer(
            text="❌ You need at least $1.00 to request a withdrawal.",
            show_alert=True
        )
        return ConversationHandler.END  # Conversation এখানেই শেষ

    # পুরনো মেসেজটি ডিলিট করে দিন
    await query.message.delete()

    # নতুন প্রম্পট মেসেজ পাঠান
    text = (
        "━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "      💳 *Enter Card Name*      \n"
        "━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "📝 *Please enter your card name* to proceed with your withdrawal request\\.\n\n"
        "📌 _Example:_ `BEP 20`, `TRC 20`\n\n"
        "⚠️ *Note:* Withdrawals are only supported for *Leader* cards at this time\\.\n\n"
        "❌ _To cancel the process, type_ */cancel* _anytime\\._"
    )

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=escape_markdown(text, version=2),
        parse_mode="MarkdownV2"
    )

    # ✅ Conversation-কে পরবর্তী ধাপে যেতে বলুন
    return CARD_NAME
