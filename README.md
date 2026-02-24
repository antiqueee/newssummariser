# News Summariser Bot

Telegram-бот, который собирает посты из Telegram-каналов и делает краткую AI-сводку по запросу.

## Как работает

1. Пользователь отправляет `/digest`
2. Бот показывает кнопки: **1 день / 3 дня / 7 дней / 14 дней**
3. Бот читает посты из настроенных каналов через Telethon (user API)
4. Отправляет тексты в OpenRouter (Gemini) для суммаризации
5. Возвращает структурированную сводку

## Установка

```bash
pip install -r requirements.txt
cp .env.example .env
# Заполни .env своими данными
```

## Настройка `.env`

| Переменная | Описание |
|---|---|
| `BOT_TOKEN` | Токен бота от @BotFather |
| `TG_API_ID` | API ID с https://my.telegram.org/apps |
| `TG_API_HASH` | API Hash с https://my.telegram.org/apps |
| `TG_PHONE` | Твой номер телефона (для авторизации Telethon) |
| `OPENROUTER_API_KEY` | API ключ с https://openrouter.ai/keys |
| `OPENROUTER_MODEL` | Модель (по умолчанию `google/gemini-flash-1.5`) |
| `CHANNELS` | Username каналов через запятую (например: `durov,bbcrussian`) |
| `ALLOWED_USERS` | Telegram ID пользователей с доступом (пусто = все) |

## Первый запуск

При первом запуске Telethon попросит ввести код из SMS — это нормально. После авторизации создаётся файл `news_session.session`, который хранит сессию.

```bash
python bot.py
```

## Команды бота

- `/start` — приветствие и список каналов
- `/digest` — запросить сводку с выбором периода
- `/channels` — показать список отслеживаемых каналов
