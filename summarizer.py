"""
Суммаризация новостей через OpenRouter API (Gemini).
"""
from __future__ import annotations

import httpx

import config
from reader import Post

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

SYSTEM_PROMPT = """Ты — новостной редактор. Твоя задача — составить краткую сводку новостей на русском языке.

Правила:
- Группируй новости по темам, не по каналам
- Выдели 5–10 самых важных событий
- Каждый пункт — 1–2 предложения, ёмко и по существу
- В конце каждого пункта укажи источник (ссылку на пост, если есть)
- Не добавляй вводных фраз вроде "Вот сводка" — сразу по делу
- Формат: маркированный список с эмодзи-категорией перед темой
"""


def _build_user_message(posts: list[Post], days: int) -> str:
    lines = [f"Сводка новостей за последние {days} дн.:\n"]
    for post in posts:
        date_str = post.date.strftime("%d.%m %H:%M")
        source = f" [{post.url}]" if post.url else f" [{post.channel}]"
        # Обрезаем слишком длинные посты
        text = post.text[:800] + ("…" if len(post.text) > 800 else "")
        lines.append(f"[{date_str}]{source}\n{text}\n")
    return "\n".join(lines)


async def summarize(posts: list[Post], days: int) -> str:
    if not posts:
        return "За выбранный период новостей не найдено."

    user_message = _build_user_message(posts, days)

    payload = {
        "model": config.OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        "max_tokens": 2048,
    }

    headers = {
        "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/newssummariser",
        "X-Title": "NewsSummariserBot",
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(OPENROUTER_URL, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()

    return data["choices"][0]["message"]["content"].strip()
