
from telegram import Update
from telegram.ext import ContextTypes
from database import get_current_2fa, update_2fa_password, set_2fa_password


# async def set_2fa_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     try:
#         # Check argument count
#         if len(context.args) != 1:
#             await update.message.reply_text("❌ Use: /set2fa <new_2fa>")
#             return

#         new_2fa = int(context.args[0])

#         # Check if 2FA already exists
#         current_data = get_current_2fa()
#         if current_data and current_data.get("2fa"):
#             await update.message.reply_text("❌ 2FA already set. Use /change2fa to update.")
#             return

#         # Save new 2FA password
#         update_result = insert_2fa_password(new_2fa)
#         if update_result.upserted_id:
#             await update.message.reply_text("✅ 2FA password set successfully.")
#         else:
#             await update.message.reply_text("⚠️ Could not set 2FA. Try again.")

#     except Exception as e:
#         await update.message.reply_text(f"❌ Error: {e}")


async def set_2fa_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        # Check argument count
        if len(context.args) != 1:
            await update.message.reply_text("❌ Use: /set2fa <new_2fa>")
            return

        new_2fa = int(context.args[0])

        # Check if 2FA already exists
        current_data = get_current_2fa()
        print(current_data)
        if current_data and current_data.get("2fa"):
            await update.message.reply_text("❌ 2FA already set. Use /change2fa to update.")
            return

        # Save new 2FA password
        update_result = set_2fa_password(new_2fa)
        if update_result.upserted_id or update_result.modified_count:
            await update.message.reply_text("✅ 2FA password set successfully.")
        else:
            await update.message.reply_text("⚠️ Could not set 2FA. Try again.")

    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


async def change_2fa_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        # Check argument count
        if len(context.args) != 2:
            await update.message.reply_text("❌ use /change2fa <old_2fa> <new_2fa>")
            return

        old_2fa = int(context.args[0])
        new_2fa = int(context.args[1])

        # Get current 2FA value
        current_data = get_current_2fa()
        if not current_data:
            await update.message.reply_text("❌ 2FA system not initialized.")
            return

        current_2fa = current_data.get("2fa")
        if old_2fa != current_2fa:
            await update.message.reply_text("❌ Incorrect old 2FA password.")
            return

        # Update with new password
        update_result = update_2fa_password(new_2fa)
        if update_result.modified_count:
            await update.message.reply_text("✅ 2FA password updated successfully.")
        else:
            await update.message.reply_text("⚠️ 2FA password was not updated. (Same value?)")

    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")
