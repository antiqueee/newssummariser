"""
Telegram-бот для создания новостных сводок.

Команды:
  /start   — приветствие
  /digest  — запросить сводку (выбор периода кнопками)
  /channels — показать список каналов для мониторинга
"""
from __future__ import annotations

import asyncio
import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

import config
import reader
import summarizer

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Кнопки выбора периода
PERIOD_KEYBOARD = InlineKeyboardMarkup(
    [
        [
            InlineKeyboardButton("За 1 день", callback_data="period:1d"),
            InlineKeyboardButton("За 3 дня", callback_data="period:3d"),
        ],
        [
            InlineKeyboardButton("За 7 дней", callback_data="period:7d"),
            InlineKeyboardButton("За 14 дней", callback_data="period:14d"),
        ],
    ]
)

PERIOD_LABELS = {
    "1d": "1 день",
    "3d": "3 дня",
    "7d": "7 дней",
    "14d": "14 дней",
}


def is_allowed(user_id: int) -> bool:
    if not config.ALLOWED_USERS:
        return True
    return user_id in config.ALLOWED_USERS


def access_denied_text() -> str:
    return "У вас нет доступа к этому боту."


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_allowed(update.effective_user.id):
        await update.message.reply_text(access_denied_text())
        return

    channels_list = "\n".join(f"  • {c}" for c in config.CHANNELS) or "  (каналы не настроены)"
    text = (
        "Привет! Я собираю новости из Telegram-каналов и делаю краткую сводку с помощью AI.\n\n"
        f"Отслеживаемые каналы:\n{channels_list}\n\n"
        "Используй /digest чтобы получить сводку."
    )
    await update.message.reply_text(text)


async def cmd_channels(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_allowed(update.effective_user.id):
        await update.message.reply_text(access_denied_text())
        return

    if not config.CHANNELS:
        await update.message.reply_text(
            "Каналы не настроены. Добавь их в переменную CHANNELS в .env файле."
        )
        return

    channels_list = "\n".join(f"  • {c}" for c in config.CHANNELS)
    await update.message.reply_text(f"Отслеживаемые каналы:\n{channels_list}")


async def cmd_digest(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_allowed(update.effective_user.id):
        await update.message.reply_text(access_denied_text())
        return

    if not config.CHANNELS:
        await update.message.reply_text(
            "Каналы не настроены. Добавь их в переменную CHANNELS в .env файле."
        )
        return

    await update.message.reply_text(
        "За какой период сделать сводку?",
        reply_markup=PERIOD_KEYBOARD,
    )


async def on_period_selected(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    if not is_allowed(query.from_user.id):
        await query.edit_message_text(access_denied_text())
        return

    _, period_key = query.data.split(":", 1)
    days = config.PERIODS.get(period_key)
    if days is None:
        await query.edit_message_text("Неизвестный период.")
        return

    label = PERIOD_LABELS[period_key]
    await query.edit_message_text(f"Собираю новости за {label}...")

    try:
        posts = await reader.fetch_posts(config.CHANNELS, days)
    except Exception as exc:
        logger.exception("Ошибка при чтении каналов")
        await query.edit_message_text(f"Ошибка при чтении каналов:\n{exc}")
        return

    count = len(posts)
    if count == 0:
        await query.edit_message_text(f"За {label} новостей не найдено.")
        return

    await query.edit_message_text(f"Нашёл {count} постов за {label}. Суммаризирую...")

    try:
        summary = await summarizer.summarize(posts, days)
    except Exception as exc:
        logger.exception("Ошибка при суммаризации")
        await query.edit_message_text(f"Ошибка при суммаризации:\n{exc}")
        return

    header = f"Сводка новостей за {label} ({count} постов из {len(config.CHANNELS)} кан.):\n\n"
    full_text = header + summary

    # Telegram ограничивает сообщение 4096 символами
    if len(full_text) <= 4096:
        await query.edit_message_text(full_text, disable_web_page_preview=True)
    else:
        # Разбиваем на части
        await query.edit_message_text(header.strip())
        chunks = _split_text(summary, 4000)
        for chunk in chunks:
            await query.message.reply_text(chunk, disable_web_page_preview=True)


def _split_text(text: str, max_len: int) -> list[str]:
    """Разбить текст на части по max_len символов, по возможности по строкам."""
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for line in text.splitlines(keepends=True):
        if current_len + len(line) > max_len and current:
            chunks.append("".join(current))
            current = []
            current_len = 0
        current.append(line)
        current_len += len(line)

    if current:
        chunks.append("".join(current))

    return chunks


async def on_shutdown(application: Application) -> None:
    await reader.close_client()


def main() -> None:
    app = (
        Application.builder()
        .token(config.BOT_TOKEN)
        .post_shutdown(on_shutdown)
        .build()
    )

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("digest", cmd_digest))
    app.add_handler(CommandHandler("channels", cmd_channels))
    app.add_handler(CallbackQueryHandler(on_period_selected, pattern=r"^period:"))

    logger.info("Бот запущен. Нажми Ctrl+C для остановки.")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
