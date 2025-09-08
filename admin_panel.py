from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
from handlers.account import BLOCKED_USER_IDS  # Your admin IDs list


async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    # 🔐 Check if the user is an admin
    if user_id not in BLOCKED_USER_IDS:
        return  # Silently ignore non-admins
    # ✅ Create admin panel buttons

    #  [
    #         InlineKeyboardButton("📡 Change Channel ID",
    #                              callback_data="admin_change_channel"),
    #         InlineKeyboardButton("🤖 Change Bot Token",
    #                              callback_data="admin_change_token"),
    #     ],
    keyboard = [
        [
            InlineKeyboardButton(
                "💰 Add Balance", callback_data="admin_add_balance"),
            InlineKeyboardButton("📦 Download Sessions",
                                 callback_data="admin_download_sessions"),
            InlineKeyboardButton("🔒 set 2FA Password",
                                 callback_data="admin_set_2fa"),
        ],

        [
            InlineKeyboardButton("🔒 Change 2FA Password",
                                 callback_data="admin_change_2fa"),
            InlineKeyboardButton("📈 Add Country Capacity",
                                 callback_data="admin_add_capacity"),
            InlineKeyboardButton("📈 set Country Capacity",
                                 callback_data="admin_set_capacity"),
            InlineKeyboardButton("❌ remove cap",
                                 callback_data="admin_remove_capacity"),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    # 🧾 Send the admin panel
    await update.message.reply_text(
        "🔧 *Admin Control Panel* — Select an action:",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )
