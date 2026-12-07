"""Тесты доменных сущностей."""
import pytest
from domain.entities.transcription import TranscriptionResult
from domain.value_objects.language import Language


class TestTranscriptionResult:
    def test_word_count(self):
        result = TranscriptionResult(
            text="привет мир",
            language=Language.russian(),
            confidence=0.95,
        )
        assert result.word_count == 2
    
    def test_word_count_empty(self):
        result = TranscriptionResult(
            text="",
            language=Language.russian(),
            confidence=0.0,
        )
        assert result.word_count == 0
    
    def test_is_empty_true(self):
        result = TranscriptionResult(
            text="",
            language=Language.russian(),
            confidence=0.0,
        )
        assert result.is_empty is True
    
    def test_is_empty_false(self):
        result = TranscriptionResult(
            text="тест",
            language=Language.russian(),
            confidence=0.9,
        )
        assert result.is_empty is False
    
    def test_with_duration(self):
        result = TranscriptionResult(
            text="тест",
            language=Language.russian(),
            confidence=0.9,
        )
        new_result = result.with_duration(1.5)
        assert new_result.duration_sec == 1.5
        assert new_result.text == "тест"  # Остальное не изменилось


class TestLanguage:
    def test_russian(self):
        lang = Language.russian()
        assert lang.code == "ru"
        assert lang.name == "Russian"
    
    def test_english(self):
        lang = Language.english()
        assert lang.code == "en"
        assert lang.name == "English"
    
    def test_from_code_known(self):
        lang = Language.from_code("ru")
        assert lang.code == "ru"
        assert lang.name == "Russian"
    
    def test_from_code_unknown(self):
        lang = Language.from_code("fr")
        assert lang.code == "fr"
        assert lang.name == "FR"
    
    def test_str(self):
        lang = Language.russian()
        assert str(lang) == "ru"
    
    def test_frozen(self):
        lang = Language.russian()
        with pytest.raises(AttributeError):
            lang.code = "en"  # type: ignore