"""Порт для сбора метрик."""
from abc import ABC, abstractmethod
from typing import Dict, Any
from pathlib import Path


class MetricsPort(ABC):
    """Абстрактный интерфейс сборщика метрик."""
    
    @abstractmethod
    def record_transcription(
        self,
        raw_text: str,
        corrected_text: str,
        duration_sec: float,
        mode: str,
        errors_count: int = 0,
    ) -> None:
        """Записывает метрику транскрибации."""
        pass
    
    @abstractmethod
    def get_summary(self) -> Dict[str, Any]:
        """Возвращает сводку метрик."""
        pass
    
    @abstractmethod
    def export(self) -> Path:
        """Экспортирует метрики в файл."""
        pass