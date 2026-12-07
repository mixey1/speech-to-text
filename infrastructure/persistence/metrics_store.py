"""Сбор и хранение метрик работы приложения."""
import json
import time
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime

from domain.ports.metrics_port import MetricsPort


class MetricsStore(MetricsPort):
    """Собирает метрики: время транскрибации, количество слов, точность."""
    
    def __init__(self, enabled: bool = True, export_path: str = "stats/stats.json"):
        self.enabled = enabled
        self.export_path = Path(export_path)
        self._records: List[Dict[str, Any]] = []
        self._session_start = time.time()
        self._load_existing()
    
    def _load_existing(self) -> None:
        """Загружает существующие записи, если файл существует."""
        if self.export_path.exists():
            try:
                with open(self.export_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self._records = data.get("records", [])
            except Exception:
                self._records = []
    
    def record_transcription(
        self,
        raw_text: str,
        corrected_text: str,
        duration_sec: float,
        mode: str,
        errors_count: int = 0,
    ) -> None:
        if not self.enabled:
            return
        
        self._records.append({
            "timestamp": datetime.now().isoformat(),
            "raw_text": raw_text,
            "corrected_text": corrected_text,
            "duration_sec": round(duration_sec, 3),
            "mode": mode,
            "words_raw": len(raw_text.split()),
            "words_corrected": len(corrected_text.split()),
            "errors_count": errors_count,
            "accuracy": self._estimate_accuracy(raw_text, corrected_text),
        })
        
        # Автосохранение после каждой записи
        self._save()
    
    @staticmethod
    def _estimate_accuracy(raw: str, corrected: str) -> float:
        """Оценка точности: доля неизменённых слов."""
        raw_words = raw.split()
        corr_words = corrected.split()
        if not raw_words:
            return 1.0
        matches = sum(1 for a, b in zip(raw_words, corr_words) if a == b)
        return round(matches / max(len(raw_words), len(corr_words)), 3)
    
    def get_summary(self) -> Dict[str, Any]:
        if not self._records:
            return {
                "total_sessions": 0,
                "total_words": 0,
                "total_duration_sec": 0.0,
                "avg_duration_sec": 0.0,
                "total_errors": 0,
                "avg_accuracy": 0.0,
                "by_mode": {},
            }
        
        return {
            "total_sessions": len(self._records),
            "total_words": sum(r["words_corrected"] for r in self._records),
            "total_duration_sec": round(sum(r["duration_sec"] for r in self._records), 2),
            "avg_duration_sec": round(
                sum(r["duration_sec"] for r in self._records) / len(self._records), 3
            ),
            "total_errors": sum(r["errors_count"] for r in self._records),
            "avg_accuracy": round(
                sum(r["accuracy"] for r in self._records) / len(self._records), 3
            ),
            "by_mode": self._group_by_mode(),
        }
    
    def _group_by_mode(self) -> Dict[str, int]:
        groups: Dict[str, int] = {}
        for r in self._records:
            groups[r["mode"]] = groups.get(r["mode"], 0) + 1
        return groups
    
    def export(self) -> Path:
        self._save()
        return self.export_path
    
    def _save(self) -> None:
        """Сохраняет метрики в файл."""
        self.export_path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "summary": self.get_summary(),
            "session_duration_sec": round(time.time() - self._session_start, 2),
            "records": self._records,
        }
        with open(self.export_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)