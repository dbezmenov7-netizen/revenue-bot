from telegram import Update
from telegram.ext import ContextTypes


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Привет! Я считаю общую выручку по Excel-файлу.\n\n"
        "Просто загрузи файл в этот чат — я найду столбец с выручкой "
        "и верну итоговую сумму.\n\n"
        "Поддерживаемые форматы: .xlsx, .xls\n"
        "Максимальный размер файла: 10 МБ"
    )
