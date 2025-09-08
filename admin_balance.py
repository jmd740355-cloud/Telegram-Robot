from telegram import Update
from telegram.ext import ContextTypes
from database import add_user_balance, get_user_data
from handlers.account import BLOCKED_USER_IDS


async def add_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in BLOCKED_USER_IDS:
        await update.message.reply_text("⛔️ আপনি এই কমান্ড ব্যবহার করতে পারবেন না।")
        return

    if len(context.args) != 2:
        await update.message.reply_text("\⚠️ ব্যবহারঃ '/addbalance' <user_id> <amount>")
        return

    try:
        user_id = int(context.args[0])
        amount = float(context.args[1])
    except ValueError:
        await update.message.reply_text("⚠️ user_id বা amount সঠিকভাবে দিন।")
        return

    user = get_user_data(user_id)
    if not user:
        await update.message.reply_text("❌ এই user_id খুঁজে পাওয়া যায়নি।")
        return

    add_user_balance(user_id, amount)
    await update.message.reply_text(f"✅ {user_id} ইউজারের ব্যালেন্স {amount}৳ বাড়ানো হয়েছে।")
