import pytest

from src.assistant.textnorm import normalize_question


def test_normalizes_extra_spaces():
    assert normalize_question("  Merhaba   dünya  ") == "Merhaba dünya"


def test_preserves_turkish_characters():
    assert normalize_question("İstanbul'da kaç araç var?") == "İstanbul'da kaç araç var?"


def test_empty_question():
    assert normalize_question("   ") == ""


def test_rejects_non_string_input():
    with pytest.raises(TypeError):
        normalize_question(123)
