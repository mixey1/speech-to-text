"""Сущности домена: транскрибация."""
from dataclasses import dataclass
from domain.value_objects.language import Language


@dataclass(frozen=True)
class TranscriptionResult:
    """Результат транскрибации аудио."""
    text: str
    language: Language
    confidence: float  # 0.0 - 1.0
    duration_sec: float = 0.0
    
    @property
    def word_count(self) -> int:
        return len(self.text.split()) if self.text else 0
    
    @property
    def is_empty(self) -> bool:
        return not self.text.strip()
    
    def with_duration(self, duration: float) -> "TranscriptionResult":
        """Возвращает копию с обновлённой длительностью."""
        return TranscriptionResult(
            text=self.text,
            language=self.language,
            confidence=self.confidence,
            duration_sec=duration,
        )


@dataclass(frozen=True)
class AudioBuffer:
    """Буфер аудио-данных."""
    samples: bytes  # numpy array в байтах
    sample_rate: int
    channels: int = 1
    
    @property
    def duration_sec(self) -> float:
        """Длительность в секундах."""
        import numpy as np
        arr = np.frombuffer(self.samples, dtype=np.float32)
        return len(arr) / self.sample_rate