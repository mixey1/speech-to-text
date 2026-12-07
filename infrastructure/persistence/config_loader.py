"""Загрузчик конфигурации (реализация ConfigPort)."""
import yaml
import shutil
from pathlib import Path
from typing import Any
from domain.ports.config_port import ConfigPort


DEFAULT_CONFIG = {
    "recording": {
        "sample_rate": 16000,
        "block_size": 512,
        "speech_threshold": 0.5,
        "silence_duration": 1.2,
        "min_recording_seconds": 0.5,
        "max_recording_seconds": 120,
        "continuous_chunk_duration": 10.0,
    },
    "whisper": {
        "model_size": "small",
        "device": "cpu",
        "compute_type": "int8",
        "language": "ru",
        "beam_size": 5,
        "domain_prompt": "",
    },
    "behavior": {
        "paste_mode": "insert",
        "spellcheck_enabled": True,
        "sound_notifications": True,
        "visual_notifications": True,
    },
    "hotkeys": {
        "record": "ctrl+alt+space",
        "continuous": "ctrl+shift+c",
        "manual": "ctrl+alt+r",
        "stop_manual": "ctrl+alt+s",
        "mode_1": "ctrl+alt+1",
        "mode_2": "ctrl+alt+2",
        "mode_3": "ctrl+alt+3",
        "export_stats": "ctrl+alt+e",
        "exit": "ctrl+q",
    },
    "replacements": [
        {"pattern": r"\bточка\b", "replacement": "."},
        {"pattern": r"\bзапятая\b", "replacement": ","},
        {"pattern": r"\bвопросительный знак\b", "replacement": "?"},
        {"pattern": r"\bвосклицательный знак\b", "replacement": "!"},
        {"pattern": r"\bнов[ао]й абза[цц]\b", "replacement": "\n"},
        {"pattern": r"\bтире\b", "replacement": "—"},
    ],
    "commands": {
        "очистить": {"action": "clear"},
        "перенос строки": {"action": "newline"},
        "отмена": {"action": "cancel"},
    },
    "macros": {},
    "bot_commands": {},
    "plugins": {"enabled": True, "directory": "plugins"},
    "stats": {"enabled": True, "export_path": "stats/stats.json"},
    "sync": {"enabled": False, "provider": "local", "cloud_path": ""},
}


class ConfigLoader(ConfigPort):
    """Загрузчик YAML-конфигурации."""
    
    def __init__(self, config_path: str = "settings.yaml"):
        self._path = Path(config_path)
        self._config: dict = {}
    
    def load(self) -> dict:
        """Загружает конфигурацию."""
        if not self._path.exists():
            self._config = DEFAULT_CONFIG.copy()
            self.save()
            return self._config
        
        with open(self._path, "r", encoding="utf-8") as f:
            user_config = yaml.safe_load(f) or {}
        
        self._config = self._deep_merge(DEFAULT_CONFIG, user_config)
        return self._config
    
    def save(self) -> None:
        """Сохраняет конфигурацию."""
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._path, "w", encoding="utf-8") as f:
            yaml.safe_dump(self._config, f, allow_unicode=True, sort_keys=False)
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """Получает значение по пути."""
        keys = key_path.split(".")
        value = self._config
        for k in keys:
            if not isinstance(value, dict) or k not in value:
                return default
            value = value[k]
        return value
    
    def set(self, key_path: str, value: Any) -> None:
        """Устанавливает значение."""
        keys = key_path.split(".")
        d = self._config
        for k in keys[:-1]:
            d = d.setdefault(k, {})
        d[keys[-1]] = value
    
    @staticmethod
    def _deep_merge(default: dict, override: dict) -> dict:
        """Рекурсивное слияние словарей."""
        result = default.copy()
        for k, v in override.items():
            if k in result and isinstance(result[k], dict) and isinstance(v, dict):
                result[k] = ConfigLoader._deep_merge(result[k], v)
            else:
                result[k] = v
        return result