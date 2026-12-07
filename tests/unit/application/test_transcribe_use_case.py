"""Тесты use case транскрибации."""
import pytest
import numpy as np
from application.use_cases.transcribe import TranscribeUseCase
from domain.entities.transcription import TranscriptionResult
from domain.value_objects.language import Language


class TestTranscribeUseCase:
    def test_execute_returns_result(self, mock_transcriber, sample_audio):
        use_case = TranscribeUseCase(mock_transcriber)
        
        result = use_case.execute(sample_audio, Language.russian())
        
        assert result.text == "привет мир"
        assert result.language.code == "ru"
        assert result.duration_sec > 0  # Время обработки обновлено
        mock_transcriber.transcribe.assert_called_once()
    
    def test_execute_with_default_language(self, mock_transcriber, sample_audio):
        use_case = TranscribeUseCase(mock_transcriber)
        
        result = use_case.execute(sample_audio)
        
        mock_transcriber.transcribe.assert_called_once_with(sample_audio, None)
    
    def test_execute_measures_time(self, mock_transcriber, sample_audio):
        import time
        def slow_transcribe(*args, **kwargs):
            time.sleep(0.1)
            return TranscriptionResult(
                text="тест",
                language=Language.russian(),
                confidence=0.9,
            )
        mock_transcriber.transcribe.side_effect = slow_transcribe
        
        use_case = TranscribeUseCase(mock_transcriber)
        result = use_case.execute(sample_audio)
        
        assert result.duration_sec >= 0.1