import config


def format_total(value: float) -> str:
    """Форматирует число в строку вида «69 403 892,64 ₽»."""
    formatted = f"{value:,.2f}".replace(",", " ").replace(".", ",")
    return f"{formatted} {config.CURRENCY_SYMBOL}"
