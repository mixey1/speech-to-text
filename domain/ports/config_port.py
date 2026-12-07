"""Порт для конфигурации."""
from abc import ABC, abstractmethod
from typing import Any


class ConfigPort(ABC):
    """Абстрактный интерфейс конфигурации."""
    
    @abstractmethod
    def get(self, key_path: str, default: Any = None) -> Any:
        """Получает значение по пути (например, 'whisper.model_size')."""
        pass
    
    @abstractmethod
    def set(self, key_path: str, value: Any) -> None:
        """Устанавливает значение."""
        pass
    
    @abstractmethod
    def save(self) -> None:
        """Сохраняет конфигурацию."""
        pass