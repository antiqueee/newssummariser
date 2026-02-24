"""One-time authentication script. Run once to create session file."""
import asyncio
from telethon import TelegramClient
from telethon.errors import (
    FloodWaitError,
    PhoneNumberInvalidError,
    PhoneCodeInvalidError,
    PhoneCodeExpiredError,
    SessionPasswordNeededError,
)

API_ID = 37214073
API_HASH = "f02c3671d2cae66c27caf43a1d57670d"
PHONE = "+79878599214"


async def main():
    client = TelegramClient("news_session", API_ID, API_HASH)
    await client.connect()

    print(f"Отправляю код на номер {PHONE}...")
    try:
        result = await client.send_code_request(PHONE)
        print(f"Код отправлен! Тип: {result.type}")
        print()
        print(">>> Проверь SMS на телефоне ИЛИ сообщения в Telegram от аккаунта 'Telegram'")
        print()
    except FloodWaitError as e:
        print(f"ОШИБКА: Telegram заблокировал запросы на {e.seconds} секунд ({e.seconds//60} мин).")
        print(f"Подожди и попробуй снова через {e.seconds//60 + 1} минут.")
        await client.disconnect()
        return
    except PhoneNumberInvalidError:
        print(f"ОШИБКА: Номер {PHONE} некорректный.")
        await client.disconnect()
        return

    code = input("Введи полученный код (только цифры): ").strip()

    try:
        await client.sign_in(PHONE, code)
    except PhoneCodeInvalidError:
        print("ОШИБКА: Неверный код.")
        await client.disconnect()
        return
    except PhoneCodeExpiredError:
        print("ОШИБКА: Код истёк. Запусти скрипт заново.")
        await client.disconnect()
        return
    except SessionPasswordNeededError:
        print("Аккаунт защищён двухфакторной аутентификацией.")
        password = input("Введи пароль 2FA: ").strip()
        await client.sign_in(password=password)

    me = await client.get_me()
    print(f"\nУспешно! Авторизован как: {me.first_name} (@{me.username})")
    print("Файл сессии 'news_session.session' создан — теперь можно запускать bot.py")
    await client.disconnect()


asyncio.run(main())
