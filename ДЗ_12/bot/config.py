import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не задан. Заполните файл .env")

REVENUE_COLUMN_NAMES = [
    name.strip()
    for name in os.getenv(
        "REVENUE_COLUMN_NAMES",
        "Выручка,Выручка (₽),Revenue,Сумма,Итого,Продажи,Total"
    ).split(",")
    if name.strip()
]

CURRENCY_SYMBOL = os.getenv("CURRENCY_SYMBOL", "₽")

USE_AI_DETECTION = os.getenv("USE_AI_DETECTION", "True").strip().lower() == "true"

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
