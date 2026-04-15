import logging
from dataclasses import dataclass, field
from io import BytesIO
from typing import Optional

import openpyxl

from services.column_detector import detect_column

logger = logging.getLogger(__name__)


@dataclass
class ParseResult:
    success: bool
    total: float = 0.0
    column_name: str = ""
    rows_processed: int = 0
    rows_skipped: int = 0
    error_message: str = ""


def parse_excel(buffer: BytesIO, filename: str) -> ParseResult:
    """
    Читает Excel-файл из буфера, находит столбец с выручкой и суммирует значения.
    """
    try:
        wb = _open_workbook(buffer, filename)
        if wb is None:
            return ParseResult(success=False, error_message="Не удалось прочитать файл. Возможно, файл повреждён или имеет нестандартную структуру.")

        ws = wb.active
        rows = list(ws.iter_rows(values_only=True))

        if not rows:
            return ParseResult(success=False, error_message="Файл пустой — таблица не содержит данных.")

        # Заголовки — первая строка
        headers = [str(cell).strip() if cell is not None else "" for cell in rows[0]]

        if not any(headers):
            return ParseResult(success=False, error_message="Не удалось прочитать заголовки. Убедитесь, что первая строка файла содержит названия столбцов.")

        # Определяем столбец с выручкой
        column_name = detect_column(headers)
        if column_name is None:
            return ParseResult(
                success=False,
                error_message=(
                    "Не удалось определить столбец с выручкой. "
                    "Убедитесь, что в файле есть столбец с названием «Выручка», «Сумма» или «Revenue»."
                ),
            )

        col_index = headers.index(column_name)

        # Суммируем данные начиная со второй строки
        total = 0.0
        rows_processed = 0
        rows_skipped = 0

        for row in rows[1:]:
            if col_index >= len(row):
                rows_skipped += 1
                continue
            value = row[col_index]
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                total += float(value)
                rows_processed += 1
            else:
                rows_skipped += 1

        logger.info(
            "Обработан файл: столбец=%s обработано=%d пропущено=%d итого=%.2f",
            column_name, rows_processed, rows_skipped, total,
        )

        return ParseResult(
            success=True,
            total=total,
            column_name=column_name,
            rows_processed=rows_processed,
            rows_skipped=rows_skipped,
        )

    except Exception as e:
        logger.error("Ошибка при обработке файла %s: %s", filename, e)
        return ParseResult(success=False, error_message="Не удалось прочитать файл. Возможно, файл повреждён или имеет нестандартную структуру.")


def _open_workbook(buffer: BytesIO, filename: str):
    """Открывает .xlsx через openpyxl или .xls через xlrd→openpyxl."""
    try:
        if filename.lower().endswith(".xls"):
            import xlrd
            from openpyxl import Workbook

            xls_book = xlrd.open_workbook(file_contents=buffer.read())
            xls_sheet = xls_book.sheet_by_index(0)
            wb = Workbook()
            ws = wb.active
            for row_idx in range(xls_sheet.nrows):
                ws.append([xls_sheet.cell_value(row_idx, col) for col in range(xls_sheet.ncols)])
            return wb
        else:
            return openpyxl.load_workbook(buffer, data_only=True)
    except Exception as e:
        logger.error("Ошибка открытия файла %s: %s", filename, e)
        return None
