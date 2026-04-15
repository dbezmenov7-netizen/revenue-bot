import logging
from typing import Optional

import config

logger = logging.getLogger(__name__)


def detect_column(headers: list[str]) -> Optional[str]:
    """
    Определяет название столбца с выручкой.
    Приоритет: точное совпадение → частичное совпадение → ИИ-классификация.
    Возвращает название столбца или None.
    """
    keywords = [k.lower() for k in config.REVENUE_COLUMN_NAMES]

    # Уровень 1 — точное совпадение
    for header in headers:
        if header.strip().lower() in keywords:
            logger.info("Столбец найден (точное совпадение): %s", header)
            return header

    # Уровень 2 — частичное совпадение
    for header in headers:
        h = header.strip().lower()
        for kw in keywords:
            if kw in h:
                logger.info("Столбец найден (частичное совпадение): %s", header)
                return header

    # Уровень 3 — ИИ-классификация через Claude API
    if config.USE_AI_DETECTION and config.ANTHROPIC_API_KEY:
        return _detect_with_ai(headers)

    logger.warning("Столбец с выручкой не найден. Заголовки: %s", headers)
    return None


def _detect_with_ai(headers: list[str]) -> Optional[str]:
    try:
        import anthropic

        client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
        headers_str = ", ".join(f'"{h}"' for h in headers)

        message = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=64,
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Из этих заголовков столбцов выбери тот, который скорее всего "
                        f"содержит выручку или итоговую сумму продаж: {headers_str}. "
                        f"Ответь ТОЛЬКО названием столбца, без кавычек и пояснений. "
                        f"Если подходящего столбца нет — ответь словом NONE."
                    ),
                }
            ],
        )

        result = message.content[0].text.strip()
        if result.upper() == "NONE":
            logger.warning("ИИ не нашёл подходящий столбец")
            return None

        # Проверяем что ИИ вернул существующий заголовок
        for header in headers:
            if header.strip().lower() == result.lower():
                logger.info("Столбец найден через ИИ: %s", header)
                return header

        logger.warning("ИИ вернул несуществующий заголовок: %s", result)
        return None

    except Exception as e:
        logger.error("Ошибка при ИИ-классификации: %s", e)
        return None
