"""Порт для транскрибации аудио."""
from abc import ABC, abstractmethod
import logging
from typing import Optional
import numpy as np
from domain.entities.transcription import TranscriptionResult
from domain.value_objects.language import Language

logger = logging.getLogger(__name__)

class TranscriberPort(ABC):
    """Абстрактный интерфейс транскрибатора."""
    
    @abstractmethod
    def transcribe(
        self, 
        audio: np.ndarray, 
        language: Optional[Language] = None
    ) -> TranscriptionResult:
        """Транскрибирует аудио в текст."""
        logger.info(f"🔄 [Whisper] Начинаю транскрибацию аудио ({len(audio)} сэмплов)...")
        
        # Обрезаем тишину
        audio = self._trim_silence(audio)
        logger.info(f"🔄 [Whisper] После обрезки тишины: {len(audio)} сэмплов")
        
        lang_code = (
            language.code if language 
            else self._config.get("whisper.language", "ru")
        )
        
        logger.info(f"🔄 [Whisper] Язык: {lang_code}, beam_size: {self._config.get('whisper.beam_size', 5)}")
        
        segments, info = self._model.transcribe(
            audio,
            language=lang_code,
            beam_size=self._config.get("whisper.beam_size", 5),
            vad_filter=True,
            initial_prompt=self._config.get("whisper.domain_prompt", ""),
        )
        
        text = "".join(seg.text for seg in segments).strip()
        logger.info(f"✅ [Whisper] Распознано: '{text}' (confidence: {1.0 - info.no_speech_prob:.2f})")
        
        return TranscriptionResult(
            text=text,
            language=Language.from_code(lang_code),
            confidence=1.0 - info.no_speech_prob,
        )