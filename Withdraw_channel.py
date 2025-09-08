from telegram import Bot
from config import BOT_TOKEN, TELEGRAM_ADMIN_CHANNEL_ID

bot = Bot(token=BOT_TOKEN)

async def notify_withdraw_to_channel(user, amount):
    message = f"💸 নতুন Withdraw Request\n👤 User: {user}\n💰 Amount: {amount}৳"
    await bot.send_message(chat_id=TELEGRAM_ADMIN_CHANNEL_ID, text=message)
