import json
import os
import time
import telebot
from telebot import types

TOKEN = os.getenv("BOT_TOKEN")
SITE_URL = "https://tapsom.rgem.top/join/1bVmB0hq"
USERS_FILE = "users.json"

raw_admin_id = (os.getenv("ADMIN_ID") or "").strip()
ADMIN_ID = int(raw_admin_id) if raw_admin_id.isdigit() else None

if not TOKEN:
    raise RuntimeError("BOT_TOKEN чөйрө өзгөрмөсү табылган жок.")

if ADMIN_ID is None:
    raise RuntimeError("ADMIN_ID чөйрө өзгөрмөсү туура сан катары коюлган жок.")

bot = telebot.TeleBot(TOKEN)


def load_users() -> dict:
    if not os.path.exists(USERS_FILE):
        return {}
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def save_users(users: dict) -> None:
    tmp_file = f"{USERS_FILE}.tmp"
    with open(tmp_file, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)
    os.replace(tmp_file, USERS_FILE)


def track_user(message: types.Message) -> None:
    user = message.from_user
    if not user:
        return
    uid = str(user.id)
    now = int(time.time())
    users = load_users()

    if uid not in users:
        users[uid] = {
            "first_seen": now,
            "last_seen": now,
            "username": user.username or "",
            "first_name": user.first_name or "",
        }
    else:
        users[uid]["last_seen"] = now
        if user.username:
            users[uid]["username"] = user.username
        if user.first_name:
            users[uid]["first_name"] = user.first_name

    save_users(users)


def main_menu() -> types.ReplyKeyboardMarkup:
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("АКЧА САЙТ"))
    return markup


def link_menu() -> types.InlineKeyboardMarkup:
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("💰 Сайтка өтүү", url=SITE_URL))
    return markup


@bot.message_handler(commands=["start"])
def send_welcome(message: types.Message) -> None:
    track_user(message)
    name = message.from_user.first_name or "дос"
    bot.send_message(
        message.chat.id,
        f"Салам, {name}! 👋\n\n"
        "Акча табуу үчүн төмөнкү **АКЧА САЙТ** баскычын басыңыз:",
        reply_markup=main_menu(),
        parse_mode="Markdown",
    )


@bot.message_handler(commands=["stats"])
def send_stats(message: types.Message) -> None:
    track_user(message)
    if not message.from_user or message.from_user.id != ADMIN_ID:
        bot.send_message(message.chat.id, "Бул команда админ үчүн гана.")
        return

    users = load_users()
    now = int(time.time())
    day_ago = now - 86400
    week_ago = now - 7 * 86400

    total_users = len(users)
    active_24h = sum(1 for u in users.values() if u.get("last_seen", 0) >= day_ago)
    new_7d = sum(1 for u in users.values() if u.get("first_seen", 0) >= week_ago)

    text = (
        "📊 Боттун статистикасы\n"
        f"• Жалпы колдонуучулар: {total_users}\n"
        f"• Акыркы 24 саатта активдүү: {active_24h}\n"
        f"• Акыркы 7 күндө жаңы: {new_7d}"
    )
    bot.send_message(message.chat.id, text)


@bot.message_handler(func=lambda m: m.text == "АКЧА САЙТ")
def send_site(message: types.Message) -> None:
    track_user(message)
    text = (
        "💸 *Акча табуу мүмкүнчүлүгү!*\n\n"
        "Төмөнкү шилтеме аркылуу өтүп, каттоодон өтүңүз да, баштаңыз:\n"
        f"{SITE_URL}\n\n"
        "📌 Ийгилик каалайбыз!"
    )
    bot.send_message(
        message.chat.id,
        text,
        reply_markup=link_menu(),
        parse_mode="Markdown",
    )


if __name__ == "__main__":
    print("Бот иштеп жатат...")
    bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=30)
    
