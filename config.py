import os
from dotenv import load_dotenv

load_dotenv()


BOT_TOKEN = os.environ["BOT_TOKEN"]

TG_API_ID = int(os.environ["TG_API_ID"])
TG_API_HASH = os.environ["TG_API_HASH"]
TG_PHONE = os.environ["TG_PHONE"]

OPENROUTER_API_KEY = os.environ["OPENROUTER_API_KEY"]
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "google/gemini-flash-1.5")

_raw_channels = os.getenv("CHANNELS", "")
CHANNELS: list[str] = [c.strip() for c in _raw_channels.split(",") if c.strip()]

_raw_allowed = os.getenv("ALLOWED_USERS", "")
ALLOWED_USERS: set[int] = (
    {int(u.strip()) for u in _raw_allowed.split(",") if u.strip()}
    if _raw_allowed.strip()
    else set()
)

PERIODS = {
    "1d": 1,
    "3d": 3,
    "7d": 7,
    "14d": 14,
}
