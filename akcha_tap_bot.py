import os
import telebot
from telebot import types

TOKEN = os.getenv("BOT_TOKEN")
SITE_URL = "https://tapsom.rgem.top/join/1bVmB0hq"

if not TOKEN:
    raise RuntimeError("BOT_TOKEN чөйрө өзгөрмөсү табылган жок.")

bot = telebot.TeleBot(TOKEN)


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
    name = message.from_user.first_name or "дос"
    bot.send_message(
        message.chat.id,
        f"Салам, {name}! 👋\n\n"
        "Акча табуу үчүн төмөнкү **АКЧА САЙТ** баскычын басыңыз:",
        reply_markup=main_menu(),
        parse_mode="Markdown",
    )


@bot.message_handler(func=lambda m: m.text == "АКЧА САЙТ")
def send_site(message: types.Message) -> None:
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
    
