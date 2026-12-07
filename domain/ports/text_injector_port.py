"""Порт для вставки текста."""
from abc import ABC, abstractmethod


class TextInjectorPort(ABC):
    """Абстрактный интерфейс инжектора текста."""
    
    @abstractmethod
    def inject(self, text: str) -> None:
        """Вставляет текст в активное окно."""
        pass
    
    @abstractmethod
    def send_key(self, key: str) -> None:
        """Эмулирует нажатие клавиши."""
        pass