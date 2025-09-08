from telegram import Update
from telegram.ext import ContextTypes


async def handle_admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

# elif data == "admin_change_channel":
#         await query.edit_message_text("📡 Feature coming soon: Change Channel ID. /cancel")
#     elif data == "admin_change_token":
#         await query.edit_message_text("🤖 Feature coming soon: Change Bot Token.")
    await query.answer()
    data = query.data
    if data == "admin_add_balance":
        await query.edit_message_text("🧮 Send '/addbalance' <user_id> <amount> to add user balance.")
    elif data == "admin_download_sessions":
        await query.edit_message_text("📥 Use /download_sessions +880 to download sessions.")
    elif data == "admin_change_2fa":
        await query.edit_message_text("🔒 use /change2fa <old_2fa> <new_2fa>")
    elif data == "admin_set_2fa":
        await query.edit_message_text("🔒 use /set2fa  <new_2fa>")
    elif data == "admin_add_capacity":
        await query.edit_message_text("📈 Use: /updatecap <country_code> <capacity> <price> <unlock_time_ms>")
    elif data == "admin_set_capacity":
        await query.edit_message_text("📈 Use: /setcap <country_code> <capacity> <price> <unlock_time_ms>")
    # elif data == "admin_remove_capacity":
    #     await query.edit_message_text("❌ Use: /delcap <country_code>")
    else:
        await query.edit_message_text("❌ Unknown action.")
