from telegram import Update
from telegram.ext import ContextTypes
# from utils.capacity import capacity_collections
from datetime import datetime
import pytz


def format_status(capacity: int) -> str:
    return "🟢" if capacity > 0 else "🔴"


async def cap(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from database import get_capacity_data
    capacity_collections = get_capacity_data()
    # now = datetime.now(pytz.utc)
    # now_millis = int(now.timestamp() * 1000)

    active = 0
    total_capacity = 0

    for cap in capacity_collections:
        capacity = cap.get("capacity", 0)
        if capacity <= 0:
            continue
        flag = cap.get("country_imogi", "🏳️")
        code = cap.get("country_code", "")
        price = cap.get("price", 0.0)
        confirm_time = int(cap["unlock_time"])
        confirm_time = max(confirm_time, 0)

        if capacity > 0:
            active += 1
        total_capacity += capacity

        # Format each message block for copy
        text_block = (
            f"{flag} {code} | {'🟢' if capacity > 0 else '🔴'} {capacity} | 🔓\n"
            f"├ 💰 Free: ${price:.2f} | Limited: $0.0 | New: ${price:.2f}\n"
            f"└ ⏱️ Confirmation: {confirm_time}ms"
        )

        await update.message.reply_text(f"```\n{text_block}\n```", parse_mode="Markdown")

    # Send summary at the end
    summary = (
        "╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮\n"
        "┃ 📊 *Market Capacity Overview* ┃\n"
        "╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯\n"
        "╭───────────────────────────────╮\n"
        f"┃ 🌍 *Active Markets:* {active}/{len(capacity_collections)}\n"
        f"┃ 📦 *Total Capacity:* {total_capacity} sessions\n"
        "╰───────────────────────────────╯\n"
        "╭───────────────────────────────╮\n"
        f"┃ 📱 *Total Markets:* {len(capacity_collections)}\n"
        "┃ 🛡️ Spam Protection | 🔓 Open Receive\n"
        "╰───────────────────────────────╯"
    )

    await update.message.reply_text(summary, parse_mode="Markdown")
