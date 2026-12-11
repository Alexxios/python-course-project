from typing import Annotated

import pytest
from pydantic import AfterValidator, SecretStr, ValidationError

from api_support.schemas import Schema
from api_support.validation import safe_text, utf8_secret


class Payload(Schema):
    text: Annotated[str, AfterValidator(safe_text)]
    secret: Annotated[SecretStr, AfterValidator(utf8_secret)]


@pytest.mark.parametrize("codepoint", [0, 0xD800, 0xDFFF])
def test_invalid_text_is_rejected(codepoint):
    # Keep raw surrogates out of test parameters: report writers require UTF-8.
    value = "hello" + chr(codepoint) + "world"
    with pytest.raises(ValidationError):
        Payload(text=value, secret="valid")


def test_secret_validation_preserves_value_and_masking():
    payload = Payload(text="Привет 🌎", secret="secret\x00🔑")
    assert payload.text == "Привет 🌎"
    assert payload.secret.get_secret_value() == "secret\x00🔑"
    assert "secret" not in repr(payload.secret)
    assert payload.model_dump(mode="json")["secret"] == "**********"
    with pytest.raises(ValidationError):
        Payload(text="valid", secret="\ud800")


def test_base_schema_rejects_extra_fields_and_accepts_attributes():
    class Record:
        text = "valid"
        secret = "private"

    assert Payload.model_validate(Record()).text == "valid"
    with pytest.raises(ValidationError):
        Payload(text="valid", secret="private", unexpected=True)
