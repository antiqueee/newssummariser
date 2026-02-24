"""
Чтение сообщений из Telegram-каналов через Telethon (user account API).
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from dataclasses import dataclass

from telethon import TelegramClient
from telethon.tl.types import Message

import config


@dataclass
class Post:
    channel: str
    date: datetime
    text: str
    url: str


_client: TelegramClient | None = None


async def get_client() -> TelegramClient:
    global _client
    if _client is None or not _client.is_connected():
        _client = TelegramClient(
            "news_session",
            config.TG_API_ID,
            config.TG_API_HASH,
        )
        await _client.start(phone=config.TG_PHONE)
    return _client


async def fetch_posts(channels: list[str], days: int) -> list[Post]:
    """Собрать посты из указанных каналов за последние `days` дней."""
    client = await get_client()

    cutoff = datetime.now(timezone.utc).timestamp() - days * 86400
    posts: list[Post] = []

    for channel in channels:
        try:
            entity = await client.get_entity(channel)
            async for message in client.iter_messages(entity, reverse=False):
                msg: Message = message
                if msg.date is None or msg.date.timestamp() < cutoff:
                    break
                text = msg.text or msg.message or ""
                text = text.strip()
                if not text:
                    continue
                # Формируем ссылку на пост
                username = getattr(entity, "username", None)
                if username:
                    url = f"https://t.me/{username}/{msg.id}"
                else:
                    url = ""
                posts.append(
                    Post(
                        channel=channel,
                        date=msg.date,
                        text=text,
                        url=url,
                    )
                )
        except Exception as exc:
            # Логируем ошибку, но продолжаем с другими каналами
            print(f"[reader] Ошибка при чтении канала '{channel}': {exc}")

    # Сортируем по времени (новые — в конце)
    posts.sort(key=lambda p: p.date)
    return posts


async def close_client() -> None:
    global _client
    if _client and _client.is_connected():
        await _client.disconnect()
    _client = None
