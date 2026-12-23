import pytest

from app.config import parse_config


def test_timeout_parsed_as_float():
    assert parse_config({"timeout": "5"})["timeout"] == 5.0


def test_negative_timeout_rejected():
    with pytest.raises(ValueError):
        parse_config({"timeout": -1})
