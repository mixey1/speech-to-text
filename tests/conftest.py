"""Фикстуры для тестов."""
import pytest
import numpy as np
from pathlib import Path
from unittest.mock import MagicMock

from domain.value_objects.language import Language
from domain.entities.transcription import TranscriptionResult
from domain.ports.config_port import ConfigPort
from domain.ports.transcriber_port import TranscriberPort
from domain.ports.spell_checker_port import SpellCheckerPort
from domain.ports.text_injector_port import TextInjectorPort
from domain.ports.metrics_port import MetricsPort
from domain.ports.notification_port import SoundNotificationPort, VisualNotificationPort


@pytest.fixture
def mock_config():
    """Мок конфигурации."""
    config = MagicMock(spec=ConfigPort)
    config.get.side_effect = lambda key, default=None: {
        "whisper.model_size": "small",
        "whisper.device": "cpu",
        "whisper.compute_type": "int8",
        "whisper.language": "ru",
        "whisper.beam_size": 5,
        "whisper.domain_prompt": "",
        "behavior.spellcheck_enabled": True,
        "behavior.paste_mode": "insert",
        "behavior.sound_notifications": True,
        "behavior.visual_notifications": True,
        "stats.enabled": True,
        "stats.export_path": "stats/stats.json",
        "replacements": [],
        "commands": {},
        "macros": {},
        "bot_commands": {},
    }.get(key, default)
    return config


@pytest.fixture
def mock_transcriber():
    """Мок транскрибера."""
    transcriber = MagicMock(spec=TranscriberPort)
    transcriber.transcribe.return_value = TranscriptionResult(
        text="привет мир",
        language=Language.russian(),
        confidence=0.95,
        duration_sec=0.0,
    )
    return transcriber


@pytest.fixture
def mock_spell_checker():
    """Мок проверки орфографии."""
    checker = MagicMock(spec=SpellCheckerPort)
    checker.check.side_effect = lambda text: text
    checker.get_errors.return_value = []
    return checker


@pytest.fixture
def mock_injector():
    """Мок инжектора."""
    return MagicMock(spec=TextInjectorPort)


@pytest.fixture
def mock_metrics():
    """Мок метрик."""
    return MagicMock(spec=MetricsPort)


@pytest.fixture
def mock_sound():
    """Мок звуковых уведомлений."""
    return MagicMock(spec=SoundNotificationPort)


@pytest.fixture
def mock_visual():
    """Мок визуальных уведомлений."""
    return MagicMock(spec=VisualNotificationPort)


@pytest.fixture
def sample_audio():
    """Пример аудио (1 секунда тишины)."""
    return np.zeros(16000, dtype=np.float32)


@pytest.fixture
def sample_audio_with_speech():
    """Пример аудио с речью."""
    audio = np.zeros(16000, dtype=np.float32)
    audio[4000:12000] = 0.5  # Речь в середине
    return audio