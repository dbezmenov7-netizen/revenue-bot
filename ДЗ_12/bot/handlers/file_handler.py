import logging
from io import BytesIO

from telegram import Update
from telegram.ext import ContextTypes

from services.excel_parser import parse_excel
from utils.formatter import format_total

logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 МБ
ALLOWED_EXTENSIONS = (".xlsx", ".xls")


async def file_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    document = update.message.document

    # Валидация расширения
    file_name = document.file_name or ""
    if not file_name.lower().endswith(ALLOWED_EXTENSIONS):
        await update.message.reply_text(
            "Файл не распознан. Поддерживаются только форматы .xlsx и .xls."
        )
        return

    # Валидация размера
    if document.file_size > MAX_FILE_SIZE:
        await update.message.reply_text(
            "Файл превышает допустимый размер (10 МБ). Загрузите файл меньшего размера."
        )
        return

    await update.message.reply_text("Файл получен, обрабатываю...")

    # Скачиваем файл в память
    tg_file = await context.bot.get_file(document.file_id)
    buffer = BytesIO()
    await tg_file.download_to_memory(buffer)
    buffer.seek(0)

    logger.info(
        "Файл получен: имя=%s размер=%d user_id=%d",
        file_name,
        document.file_size,
        update.effective_user.id,
    )

    # Парсим файл и считаем выручку
    result = parse_excel(buffer, file_name)

    if not result.success:
        await update.message.reply_text(result.error_message)
        return

    total_str = format_total(result.total)
    skipped_note = f"\nПропущено строк (нечисловые): {result.rows_skipped}" if result.rows_skipped > 0 else ""

    await update.message.reply_text(
        f"Общая выручка по документу: *{total_str}*\n"
        f"Столбец: «{result.column_name}»\n"
        f"Строк обработано: {result.rows_processed}"
        f"{skipped_note}",
        parse_mode="Markdown",
    )


async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Пожалуйста, загрузите Excel-файл (.xlsx или .xls)."
    )
