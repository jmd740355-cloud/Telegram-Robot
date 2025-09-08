from telegram import Update
from telegram.ext import ContextTypes
from database import update_capacity_info, insert_capacity_info
from handlers.account import BLOCKED_USER_IDS


async def update_cap_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    try:
        if user_id not in BLOCKED_USER_IDS:
            # Example usage: /updatecap +880 100 0.25 3600000
            return
        if len(context.args) != 4:
            await update.message.reply_text("❌ Use: /updatecap <country_code> <capacity> <price> <unlock_time_ms>")
            return

        country_code = context.args[0]
        capacity = int(context.args[1])
        price = float(context.args[2])
        unlock_time = int(context.args[3])

        result = update_capacity_info(
            country_code, capacity, price, unlock_time)

        if result.modified_count:
            await update.message.reply_text(f"✅ Updated {country_code} successfully.")
        else:
            # insert_capacity_info(country_code, capacity, price, unlock_time)
            await update.message.reply_text(f"⚠️ No matching country found for {country_code}.")

    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


async def set_cap_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    try:
        if user_id not in BLOCKED_USER_IDS:
            # Example usage: /updatecap +880 100 0.25 3600000
            return
        if len(context.args) != 4:
            await update.message.reply_text("❌ Use: /updatecap <country_code> <capacity> <price> <unlock_time_ms>")
            return

        country_code = context.args[0]
        capacity = int(context.args[1])
        price = float(context.args[2])
        unlock_time = int(context.args[3])

        insert_capacity_info(country_code, capacity, price, unlock_time)
        await update.message.reply_text(f"✅ set capacity {country_code} successfully.")
        # result = update_capacity_info(
        #     country_code, capacity, price, unlock_time)

        # if result.modified_count:
        # else:
        #     await update.message.reply_text(f"⚠️ No matching country found for {country_code}.")

    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")
