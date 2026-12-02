import re
from typing import Literal

NARROW_NBSP = " "
NBSP = " "
MAX_SAFE_INTEGER = 2**53 - 1


def _check_amount(amount: object, fn: str) -> int:
    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        raise TypeError(f"money.{fn} expects a number")
    if isinstance(amount, float):
        raise ValueError(f"money.{fn} expects an integer amount: the CFA franc has no subunit")
    return amount


def format(amount: int, label: str = "FCFA", separator: str = NARROW_NBSP) -> str:  # noqa: A001
    """format(125000) == '125 000 FCFA' (non-breaking spaces)."""
    value = _check_amount(amount, "format")
    sign = "-" if value < 0 else ""
    grouped = f"{abs(value):,}".replace(",", separator)
    return f"{sign}{grouped}{NBSP}{label}" if label else f"{sign}{grouped}"



def parse(value: str) -> int:
    """Parse a formatted CFA amount into an integer."""

    if not isinstance(value, str):
        raise TypeError("money.parse expects a string")

    input_value = value.strip()

    if not input_value:
        raise TypeError("money.parse expects a non-empty string")

    # Remove an optional currency label only at the end.
    currency_pattern = r"(?:FCFA|F\s*CFA|CFA|XAF|francs?|F)$"
    cleaned = re.sub(currency_pattern, "", input_value, flags=re.IGNORECASE).strip()

    # Extract the optional negative sign.
    sign = "-" if cleaned.startswith("-") else ""
    unsigned = cleaned[1:] if sign else cleaned

    if not unsigned:
        raise TypeError("money.parse received an invalid amount")

    # Determine the thousands separator.
    separators = re.findall(r"[\s\u00A0\u202F]", unsigned)
    unique_separators = set(separators)

    if len(unique_separators) > 1:
        raise TypeError("money.parse received mixed separators")

    separator = next(iter(unique_separators), None)

    digits = unsigned

    if separator:
        escaped_separator = re.escape(separator)
        grouping_pattern = rf"[0-9]{{1,3}}(?:{escaped_separator}[0-9]{{3}})+"

        if not re.fullmatch(grouping_pattern, unsigned):
            raise TypeError("money.parse received an invalid amount format")

        digits = re.sub(r"[\s\u00A0\u202F]", "", unsigned)

    elif not re.fullmatch(r"[0-9]+", unsigned):
        raise TypeError("money.parse received an invalid amount")

    result = int(f"{sign}{digits}")

    if abs(result) > MAX_SAFE_INTEGER:
        raise OverflowError("money.parse expects a safe integer amount")

    return result


def to_words(amount: int, currency: bool = True,
             orthographe: Literal["traditionnelle", "1990"] = "traditionnelle") -> str:
    """Amount in words: to_words(125000) == 'cent vingt-cinq mille francs CFA'.

    Specified by fixtures/money/to-words.json. Not implemented yet: see the open issue.
    """
    _check_amount(amount, "to_words")
    raise NotImplementedError(
        "money.to_words is not implemented yet. Contributions welcome: see fixtures/money/to-words.json"
    )
