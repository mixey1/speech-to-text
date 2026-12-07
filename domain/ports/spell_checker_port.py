"""Порт для проверки орфографии."""
from abc import ABC, abstractmethod
from typing import List, Tuple


class SpellCheckerPort(ABC):
    """Абстрактный интерфейс проверки орфографии."""
    
    @abstractmethod
    def check(self, text: str) -> str:
        """Возвращает исправленный текст."""
        pass
    
    @abstractmethod
    def get_errors(self, text: str) -> List[Tuple[str, str, str]]:
        """
        Возвращает список ошибок.
        
        Returns:
            Список кортежей: (фрагмент, сообщение, категория)
        """
        pass
    
    @abstractmethod
    def close(self) -> None:
        """Освобождает ресурсы."""
        pass