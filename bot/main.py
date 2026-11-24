# -*- coding: utf-8 -*-
"""
Новогодний Telegram-бот «2027 от Доктора Алексея Маматова».

Сценарий:
 1. /start -> приветствие + кнопка «🎁 Получить поздравление»
 2. Рандомное пожелание (здоровье / счастье / благополучие) от Доктора Алексея Маматова
    + кнопка «🎰 Участвовать в Новогодней лотерее»
 3. Лотерея: мешок с подарками, оттуда «вылетают» билетики №1..10 (анимация редактированием сообщения)
 4. После выпадения номера — текст «Напишите свой номер билетика сюда» + кнопка
    (позже в неё будет вставлена переадресация на поддержку)

Запуск:
    export BOT_TOKEN="токен_от_BotFather"
    python bot/main.py
"""

import asyncio
import logging
import os
import random

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

import wishes as W

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Загрузка токена из .env (если файл существует) и из переменных окружения.
_ENV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")
if os.path.exists(_ENV_FILE):
    with open(_ENV_FILE, "r", encoding="utf-8") as _f:
        for _line in _f:
            _line = _line.strip()
            if _line and not _line.startswith("#") and "=" in _line:
                _k, _v = _line.split("=", 1)
                os.environ.setdefault(_k.strip(), _v.strip())

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")

# ---------------------------------------------------------------------------
# Клавиатуры
# ---------------------------------------------------------------------------

def keyboard_wish() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("🎰 Участвовать в Новогодней лотерее 🎁", callback_data="lottery"),
    ]])


def keyboard_start() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("🎁 Получить поздравление", callback_data="wish"),
    ]])



def keyboard_final() -> InlineKeyboardMarkup:
    """Финальная клавиатура: кнопка «Напишите свой номер билетика сюда» остаётся
    на сообщении с билетиком (переадресация на поддержку — позже)."""
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("📩 Напишите свой номер билетика сюда", callback_data="support"),
    ]])


# ---------------------------------------------------------------------------
# Хелперы
# ---------------------------------------------------------------------------

def random_wish() -> str:
    """Случайное пожелание о здоровье, счастье или благополучии."""
    category = random.choice([W.HEALTH_WISHES, W.HAPPY_WISHES, W.SUCCESS_WISHES])
    header = random.choice([
        "🎄 С наступающим Новым 2027 годом! ❄️",
        "🥂 Новый 2027 год уже у порога! 🎆",
        "⛄ Поздравляю с наступающим 2027-м! 🎅",
        "🌟 Куранты вот-вот пробьют двенадцать... 2027 близко! 🕛",
    ])
    body = random.choice(category)
    garland = random.choice(["🔴🟡🟢🔵", "✨🎄✨", "❄️⛄❄️", "🎁🎉🎁"])
    return (
        f"{garland} {header} {garland}\n\n"
        f"{body}\n\n"
        f"{W.AUTHOR_SIGNATURE}"
    )


def snow_decor(text: str) -> str:
    """Добавляет «снега» и «фонариков» к тексту — новогодний дизайн чата."""
    lights = random.choice([
        "💡🔴💡🟢💡🔵💡",
        "🏮✨🏮✨🏮",
        "🔅🎄🔆🎄🔅",
    ])
    return f"❄️  ·  ✦  ·  ❄️\n{lights}\n\n{text}\n\n{lights}\n❄️  ·  ✦  ·  ❄️"


# ---------------------------------------------------------------------------
# Обработчики
# ---------------------------------------------------------------------------

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    await chat.send_action("typing")
    await asyncio.sleep(0.6)
    await update.message.reply_text(
        snow_decor(W.GREETING),
        reply_markup=keyboard_start(),
    )


async def on_wish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    msg = query.message
    # Имитируем «написание» поздравления
    await context.bot.send_chat_action(chat_id=msg.chat_id, action="typing")
    await asyncio.sleep(1.0)
    await msg.edit_text(
        snow_decor(random_wish()),
        reply_markup=keyboard_wish(),
    )


async def on_lottery(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Анимация: мешок с подарками, из которого вылетают билетики №1..10."""
    query = update.callback_query
    await query.answer()
    msg = query.message

    intro_frames = [
        "🎒 Мешок Деда Мороза появляется из-за ёлки... 🎄",
        "🎒🎁 Мешок дрожит — внутри подарки и билетики!",
        W.TICKET_FLYING,
    ]
    for frame in intro_frames:
        await msg.edit_text(snow_decor(frame))
        await asyncio.sleep(0.9)

    # Билетик «крутится»: показываем случайные номера, постепенно замедляясь
    final_number = random.randint(1, 10)
    spin_frames = ["🎫 𝟷..𝟿?", "🎫 💨", "🎫 ✨", "🎫 ❓"] * 3
    for i, frame in enumerate(spin_frames):
        await msg.edit_text(snow_decor(f"{frame}   ...номер крутится..."))
        await asyncio.sleep(0.25 + i * 0.03)

    # Финальный билетик — ОДНО сообщение, которое ОСТАЁТСЯ В ЧАТЕ:
    # номер + текст про Новогоднюю Распродажу + кнопка «Напишите свой номер сюда».
    emoji = W.TICKET_EMOJIS[final_number]
    result = W.RESULT_TEMPLATE.format(number=final_number, emoji=emoji)
    await msg.edit_text(snow_decor("🎫✨ БИЛЕТИК ВЫЛЕТЕЛ! ✨🎫"))
    await query.message.reply_text(
        snow_decor(result),
        reply_markup=keyboard_final(),
    )


async def on_support(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Заглушка кнопки «Напишите свой номер билетика сюда».

    Сюда позже будет вставлена переадресация на поддержку (url-кнопка или deep-link).
    Ничего не отправляем в чат, чтобы не дублировать билетик, — только подсказка.
    """
    query = update.callback_query
    await query.answer("💬 Здесь появится переадресация на поддержку после реализации!")


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.error("Exception while handling an update:", exc_info=context.error)


def main():
    if not BOT_TOKEN:
        raise SystemExit(
            "❌ Не задан токен. Экспортируйте переменную окружения BOT_TOKEN:\n"
            '   export BOT_TOKEN="123456:ABC-DEF..." && python bot/main.py'
        )

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .read_timeout(30)
        .write_timeout(30)
        .get_updates_read_timeout(90)
        .connection_pool_size(8)
        .build()
    )

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CallbackQueryHandler(on_wish, pattern=r"^wish$"))
    app.add_handler(CallbackQueryHandler(on_lottery, pattern=r"^lottery$"))
    app.add_handler(CallbackQueryHandler(on_support, pattern=r"^support$"))
    app.add_error_handler(error_handler)

    logger.info("🎄 Новогодний бот запущен. Ждём гостей со всего света!")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
