"""Тесты WhisperAdapter."""
import pytest
import numpy as np
from unittest.mock import patch, MagicMock
from infrastructure.adapters.whisper_adapter import WhisperAdapter
from domain.value_objects.language import Language


class TestWhisperAdapter:
    @patch("infrastructure.adapters.whisper_adapter.WhisperModel")
    def test_transcribe_calls_model(self, mock_model_class, mock_config):
        # Мокаем модель
        mock_model = MagicMock()
        mock_model_class.return_value = mock_model
        
        # Мокаем результат транскрибации
        mock_segment = MagicMock()
        mock_segment.text = "привет"
        mock_info = MagicMock()
        mock_info.no_speech_prob = 0.1
        mock_model.transcribe.return_value = ([mock_segment], mock_info)
        
        adapter = WhisperAdapter(mock_config)
        audio = np.zeros(16000, dtype=np.float32)
        
        result = adapter.transcribe(audio, Language.russian())
        
        assert result.text == "привет"
        assert result.language.code == "ru"
        assert result.confidence == 0.9
        mock_model.transcribe.assert_called_once()
    
    @patch("infrastructure.adapters.whisper_adapter.WhisperModel")
    def test_trim_silence(self, mock_model_class, mock_config):
        mock_model_class.return_value = MagicMock()
        adapter = WhisperAdapter(mock_config)
        
        # Аудио с тишиной в начале и конце
        audio = np.zeros(32000, dtype=np.float32)
        audio[8000:24000] = 0.5  # Речь в середине
        
        trimmed = adapter._trim_silence(audio)
        
        assert len(trimmed) < len(audio)
        assert len(trimmed) > 16000  # Не слишком короткое