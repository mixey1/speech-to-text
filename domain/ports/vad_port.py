"""Порт для Voice Activity Detection."""
from abc import ABC, abstractmethod
import numpy as np


class VADPort(ABC):
    """Абстрактный интерфейс VAD."""
    
    @abstractmethod
    def detect_speech(self, audio_chunk: np.ndarray, sample_rate: int) -> float:
        """
        Определяет вероятность речи в аудио-чанке.
        
        Returns:
            Вероятность речи (0.0 - 1.0)
        """
        pass
    
    @abstractmethod
    def reset_states(self) -> None:
        """Сбрасывает состояние модели (между записями)."""
        pass