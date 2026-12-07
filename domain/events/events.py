"""Domain Events — события, происходящие в системе."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from domain.entities.transcription import TranscriptionResult


@dataclass(frozen=True)
class RecordingStarted:
    """Начало записи."""
    mode: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass(frozen=True)
class RecordingStopped:
    """Остановка записи."""
    duration_sec: float
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass(frozen=True)
class TranscriptionCompleted:
    """Транскрибация завершена."""
    result: TranscriptionResult
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass(frozen=True)
class TextInjected:
    """Текст вставлен в активное окно."""
    text: str
    mode: str  # "insert" или "clipboard"
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass(frozen=True)
class ErrorOccurred:
    """Произошла ошибка."""
    error: str
    context: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)