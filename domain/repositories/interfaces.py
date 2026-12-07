"""Абстрактные интерфейсы (ports) для инфраструктуры."""
from abc import ABC, abstractmethod
from typing import Optional
import numpy as np
from domain.entities.transcription import TranscriptionResult
from domain.value_objects.language import Language

class TranscriberPort(ABC):
    """Порт для транскрибации аудио."""
    
    @abstractmethod
    def transcribe(self, audio: np.ndarray, language: Optional[Language] = None) -> TranscriptionResult:
        """Транскрибирует аудио в текст."""
        pass

class VADPort(ABC):
    """Порт для Voice Activity Detection."""
    
    @abstractmethod
    def detect_speech(self, audio_chunk: np.ndarray, sample_rate: int) -> float:
        """Возвращает вероятность речи (0.0 - 1.0)."""
        pass
    
    @abstractmethod
    def reset_states(self) -> None:
        """Сбрасывает состояние модели."""
        pass

class SpellCheckerPort(ABC):
    """Порт для проверки орфографии."""
    
    @abstractmethod
    def check(self, text: str) -> str:
        """Возвращает исправленный текст."""
        pass
    
    @abstractmethod
    def get_errors(self, text: str) -> list[tuple[str, str, str]]:
        """Возвращает список ошибок: (фрагмент, сообщение, категория)."""
        pass

class TextInjectorPort(ABC):
    """Порт для вставки текста."""
    
    @abstractmethod
    def inject(self, text: str) -> None:
        """Вставляет текст в активное окно."""
        pass
    
    @abstractmethod
    def send_key(self, key: str) -> None:
        """Эмулирует нажатие клавиши."""
        pass

class ConfigPort(ABC):
    """Порт для конфигурации."""
    
    @abstractmethod
    def get(self, key_path: str, default=None):
        """Получает значение по пути."""
        pass
    
    @abstractmethod
    def set(self, key_path: str, value) -> None:
        """Устанавливает значение."""
        pass