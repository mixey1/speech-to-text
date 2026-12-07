"""Адаптер для faster-whisper."""
import logging
import numpy as np
from typing import Optional
from faster_whisper import WhisperModel

from domain.entities.transcription import TranscriptionResult
from domain.value_objects.language import Language
from domain.ports.transcriber_port import TranscriberPort
from domain.ports.config_port import ConfigPort

logger = logging.getLogger(__name__)


class LazyWhisperAdapter(TranscriberPort):
    """Ленивая загрузка Whisper — загружает модель только при первом использовании."""
    
    def __init__(self, config: ConfigPort):
        self._config = config
        self._adapter: Optional[WhisperAdapter] = None
    
    def transcribe(
        self, 
        audio: np.ndarray, 
        language: Optional[Language] = None
    ) -> TranscriptionResult:
        if self._adapter is None:
            logger.info("🔄 Первая транскрибация — загружаю Whisper...")
            self._adapter = WhisperAdapter(self._config)
        return self._adapter.transcribe(audio, language)
    

class WhisperAdapter(TranscriberPort):
    """Адаптер для faster-whisper."""
    
    def __init__(self, config: ConfigPort):
        self._config = config
        model_size = config.get("whisper.model_size", "small")
        device = config.get("whisper.device", "cpu")
        compute_type = config.get("whisper.compute_type", "int8")
        
        logger.info(f"🔄 Загружаю Whisper модель '{model_size}'...")
        self._model = WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type,
            cpu_threads=8,
        )
        logger.info("✅ Whisper готов")
    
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
            vad_filter=self._config.get("whisper.vad_filter", True),  # ← ИЗМЕНИЛИ: читаем из конфига
            initial_prompt=self._config.get("whisper.domain_prompt", ""),
            condition_on_previous_text=True,  # ← ДОБАВИЛИ: улучшает связность
            temperature=0.0,  # ← ДОБАВИЛИ: детерминированный режим (точнее)
            no_speech_threshold=0.6,
        )
        
        text = "".join(seg.text for seg in segments).strip()
        
        # ✅ ИСПРАВЛЕНО: В новых версиях faster-whisper используем language_probability
        # или устанавливаем 1.0 по умолчанию, если атрибут отсутствует
        confidence = getattr(info, "language_probability", None)
        if not isinstance(confidence, (int, float)):
            no_speech_prob = getattr(info, "no_speech_prob", None)
            if isinstance(no_speech_prob, (int, float)):
                confidence = 1.0 - float(no_speech_prob)
            else:
                confidence = 1.0
        confidence = float(confidence)
        
        logger.info(f"✅ [Whisper] Распознано: '{text}' (confidence: {confidence:.2f})")
        
        return TranscriptionResult(
            text=text,
            language=Language.from_code(lang_code),
            confidence=confidence,
        )
    
    def _trim_silence(
        self, 
        audio: np.ndarray, 
        threshold: float = 0.005
    ) -> np.ndarray:
        """Удаляет тишину в начале и конце аудио."""
        above_threshold = np.abs(audio) > threshold
        if not np.any(above_threshold):
            return audio
        
        indices = np.where(above_threshold)[0]
        start = max(0, indices[0] - 1600)  # 0.1 сек запаса
        end = min(len(audio), indices[-1] + 1600)
        return audio[start:end]