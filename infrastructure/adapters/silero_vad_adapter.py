"""Адаптер для Silero VAD."""
import numpy as np
import torch
from domain.ports.vad_port import VADPort


class SileroVADAdapter(VADPort):
    """Адаптер для Silero VAD через torch.hub."""
    def __init__(self):
        import os
        from pathlib import Path
        
        # 1. Указываем безопасную директорию для кэша
        cache_dir = Path.home() / ".cache" / "torch" / "hub"
        cache_dir.mkdir(parents=True, exist_ok=True)
        torch.hub.set_dir(str(cache_dir))
        
        # 2. 🔧 КЛЮЧЕВОЕ ИСПРАВЛЕНИЕ ЗАВИСАНИЯ:
        # Формируем точный локальный путь к уже скачанной папке
        local_repo_path = cache_dir / "snakers4_silero-vad_master"
        
        # 3. Загружаем строго локально (source="local"), запрещая сетевые запросы
        self._model, _ = torch.hub.load(
            repo_or_dir=str(local_repo_path),  # ← Полный локальный путь
            model="silero_vad",
            source="local",                    # ← ЗАПРЕТ сетевых проверок
            trust_repo=True,
        )
    
    def detect_speech(self, audio_chunk: np.ndarray, sample_rate: int) -> float:
        """Определяет вероятность речи."""
        tensor = torch.from_numpy(audio_chunk).float()
        return self._model(tensor, sample_rate).item()
    
    def reset_states(self) -> None:
        """Сбрасывает состояние модели."""
        self._model.reset_states()