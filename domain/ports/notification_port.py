"""Порт для уведомлений."""
from abc import ABC, abstractmethod


class SoundNotificationPort(ABC):
    """Абстрактный интерфейс звуковых уведомлений."""
    
    @abstractmethod
    def recording_started(self) -> None: ...
    
    @abstractmethod
    def recording_stopped(self) -> None: ...
    
    @abstractmethod
    def error(self) -> None: ...


class VisualNotificationPort(ABC):
    """Абстрактный интерфейс визуальных уведомлений."""
    
    @abstractmethod
    def notify(self, title: str, message: str, timeout: int = 3) -> None: ...