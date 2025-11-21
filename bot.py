from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from tinydb import TinyDB, Query
import os

# ------------------ CONFIG ------------------
TOKEN = "8385171134:AAFq5-uxAnJAjUHyJPzrAyQvwDQwlbZtsQg"
ADMIN_ID = 6174740244  # Sizning Telegram ID
DB_FILE = "db.json"
# -------------------------------------------

db = TinyDB(DB_FILE)
users_table = db.table("users")

# Referral yaratish
def generate_referral(user_id):
    return f"ref_{user_id}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    args = context.args

    # DB ga user qo'shish agar yo'q bo'lsa
    user_entry = users_table.get(Query().id == user.id)
    if not user_entry:
        users_table.insert({
            "id": user.id,
            "name": user.first_name,
            "username": user.username,
            "referrals": 0
        })

    # Referral tekshirish
    if args:
        ref_code = args[0]
        if ref_code.startswith("ref_"):
            ref_id = int(ref_code.split("_")[1])
            if ref_id != user.id:
                ref_user = users_table.get(Query().id == ref_id)
                if ref_user:
                    # referral qo'shish
                    users_table.update(
                        {"referrals": ref_user["referrals"] + 1},
                        Query().id == ref_id
                    )
                    await context.bot.send_message(
                        chat_id=ref_id,
                        text=f"✅ Sizga yangi referral qo‘shildi! Sizning umumiy referral: {ref_user['referrals'] + 1}"
                    )

    # Userga link yuborish
    referral_link = f"https://t.me/{context.bot.username}?start={generate_referral(user.id)}"
    await update.message.reply_text(
        f"Salom {user.first_name}!\nSizning referral linkingiz:\n{referral_link}"
    )

    # Adminga bildirish
    await context.bot.send_message(
        chat_id=6174740244,
        text=f"User botga kirdi: {user.first_name} (@{user.username}) ID:{user.id}"
    )

async def referrals(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    user_entry = users_table.get(Query().id == user.id)
    if user_entry:
        await update.message.reply_text(f"Sizning referral soningiz: {user_entry['referrals']}")
    else:
        await update.message.reply_text("Siz hali botga kirmagansiz.")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("referrals", referrals))

print("Bot ishga tushdi...")
app.run_polling()
