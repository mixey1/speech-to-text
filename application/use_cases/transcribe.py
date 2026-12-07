"""Use Case: транскрибация аудио."""
import time
import numpy as np
from typing import Optional
from domain.entities.transcription import TranscriptionResult
from domain.value_objects.language import Language
from domain.ports.transcriber_port import TranscriberPort


class TranscribeUseCase:
    """Транскрибирует аудио в текст."""
    
    def __init__(self, transcriber: TranscriberPort):
        self._transcriber = transcriber
    
    def execute(
        self, 
        audio: np.ndarray, 
        language: Optional[Language] = None
    ) -> TranscriptionResult:
        """
        Выполняет транскрибацию.
        
        Args:
            audio: numpy array float32 @ 16kHz
            language: язык (опционально)
        
        Returns:
            TranscriptionResult с временем обработки
        """
        start_time = time.perf_counter()
        result = self._transcriber.transcribe(audio, language)
        processing_time = max(time.perf_counter() - start_time, 1e-6)
        
        return result.with_duration(processing_time)