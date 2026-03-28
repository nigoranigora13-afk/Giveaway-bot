import os
import json
import random
from datetime import datetime, timedelta
from telegram import Bot
from telegram.ext import Updater, CommandHandler, CallbackContext, JobQueue

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_USERNAME = "lumiskin_uz"
GIVEAWAY_DURATION = 2
PRIZE = "Burt’s Bees skincare set"
DB_FILE = "giveaway_data.json"

GIVEAWAY_END = datetime.now() + timedelta(days=GIVEAWAY_DURATION)

if os.path.exists(DB_FILE):
    with open(DB_FILE, "r") as f:
        db = json.load(f)
else:
    db = {"users": {}, "invites": {}}

def start(update, context: CallbackContext):
    user = update.message.from_user.username
    args = context.args

    if not user:
        update.message.reply_text("Iltimos, Telegram username qo‘ying va qayta urinib ko‘ring.")
        return

    if user not in db["users"]:
        db["users"][user] = {"invites": 0, "joined": str(datetime.now())}

    if args:
        inviter = args[0]
        if inviter in db["users"] and user not in db["invites"]:
            db["users"][inviter]["invites"] += 1
            db["invites"][user] = inviter

    with open(DB_FILE, "w") as f:
        json.dump(db, f)

    referral_link = f"https://t.me/{CHANNEL_USERNAME}?start={user}"
    update.message.reply_text(
        f"Salom {user}! 🎉\nSizning referral link: {referral_link}\nDo‘stlaringizni taklif qiling!"
    )

def leaderboard(update, context: CallbackContext):
    sorted_users = sorted(db["users"].items(), key=lambda x: x[1]["invites"], reverse=True)
    text = "🏆 Leaderboard:\n"
    for i, (u, info) in enumerate(sorted_users[:10], start=1):
        text += f"{i}. {u}: {info['invites']} ta taklif\n"
    update.message.reply_text(text)

def pick_winner(context: CallbackContext):
    bot: Bot = context.bot
    if not db["users"]:
        bot.send_message(chat_id=f"@{CHANNEL_USERNAME}", text="Afsus, hech kim ishtirok etmadi 😢")
        return

    top_invites = max([info["invites"] for info in db["users"].values()])
    top_users = [u for u, info in db["users"].items() if info["invites"] == top_invites]

    winner = random.choice(top_users)
    message = f"🎉 Giveaway tugadi!\nG‘olib: {winner} 🎁\nSiz {PRIZE} ni yutdingiz! 💖"
    bot.send_message(chat_id=f"@{CHANNEL_USERNAME}", text=message)

updater = Updater(BOT_TOKEN)
dispatcher = updater.dispatcher
job_queue: JobQueue = updater.job_queue

dispatcher.add_handler(CommandHandler("start", start))
dispatcher.add_handler(CommandHandler("leaderboard", leaderboard))

job_queue.run_once(pick_winner, GIVEAWAY_END - datetime.now())

print("Bot ishlayapti...")
updater.start_polling()
updater.idle()p