"""Unicode validation for API text and secret values."""

from pydantic import SecretStr


def safe_text(value: str) -> str:
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("Use valid Unicode text") from exc
    if "\x00" in value:
        raise ValueError("NUL characters are not allowed")
    return value


def utf8_secret(value: SecretStr) -> SecretStr:
    try:
        value.get_secret_value().encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("Use valid Unicode text") from exc
    return value
