"""Dependency Injection Container."""
from typing import Optional
from domain.ports.config_port import ConfigPort
from domain.ports.transcriber_port import TranscriberPort
from domain.ports.vad_port import VADPort
from domain.ports.spell_checker_port import SpellCheckerPort
from domain.ports.text_injector_port import TextInjectorPort
from domain.ports.metrics_port import MetricsPort
from domain.ports.notification_port import SoundNotificationPort, VisualNotificationPort

from infrastructure.persistence.config_loader import ConfigLoader
from infrastructure.adapters.whisper_adapter import LazyWhisperAdapter, WhisperAdapter
from infrastructure.adapters.silero_vad_adapter import SileroVADAdapter
from infrastructure.adapters.language_tool_adapter import LanguageToolAdapter, LazyLanguageToolAdapter, NoopSpellChecker
from infrastructure.adapters.clipboard_adapter import ClipboardAdapter
from infrastructure.persistence.metrics_store import MetricsStore
from infrastructure.adapters.sound_adapter import SoundAdapter
from infrastructure.adapters.visual_adapter import VisualAdapter

from application.services.app_service import AppService


class DIContainer:
    """Контейнер зависимостей."""
    
    def __init__(self, config_path: str = "settings.yaml"):
        self._config: Optional[ConfigPort] = None
        self._config_path = config_path
    
    def build(self) -> AppService:
        """Собирает AppService со всеми зависимостями."""
        # 1. Конфигурация
        self._config = ConfigLoader(self._config_path)
        self._config.load()
        
        # 2. Инфраструктурные адаптеры (ленивая загрузка)
        transcriber = LazyWhisperAdapter(self._config)  # ← ИЗМЕНЕНО
        vad = None
        
        # Spell checker (ленивая загрузка)
        spell_checker = LazyLanguageToolAdapter(  # ← ИЗМЕНЕНО
            self._config.get("whisper.language", "ru")
        )
        
        injector = ClipboardAdapter(
            mode=self._config.get("behavior.paste_mode", "insert")
        )
        
        metrics = MetricsStore(
            enabled=self._config.get("stats.enabled", True),
            export_path=self._config.get("stats.export_path", "stats/stats.json"),
        )
        
        sound = SoundAdapter(
            enabled=self._config.get("behavior.sound_notifications", True)
        )
        visual = VisualAdapter(
            enabled=self._config.get("behavior.visual_notifications", True)
        )
        
        # 3. Application Service
        return AppService(
            config=self._config,
            transcriber=transcriber,
            spell_checker=spell_checker,
            injector=injector,
            metrics=metrics,
            sound_notifier=sound,
            visual_notifier=visual,
        )
    
    @property
    def config(self) -> ConfigPort:
        if self._config is None:
            raise RuntimeError("DI Container не инициализирован")
        return self._config