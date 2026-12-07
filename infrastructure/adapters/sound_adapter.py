"""Адаптер для звуковых уведомлений."""
import logging
import numpy as np
import sounddevice as sd
from domain.ports.notification_port import SoundNotificationPort

logger = logging.getLogger(__name__)


class SoundAdapter(SoundNotificationPort):
    """Воспроизводит короткие звуковые сигналы."""
    
    def __init__(self, enabled: bool = True, sample_rate: int = 22050):
        self.enabled = enabled
        self.sr = sample_rate
    
    def _beep(self, freq: float, duration: float, volume: float = 0.3) -> None:
        if not self.enabled:
            return
        try:
            t = np.linspace(0, duration, int(self.sr * duration), False)
            tone = np.sin(2 * np.pi * freq * t) * volume
            # Плавное затухание, чтобы не щёлкало
            fade = np.linspace(1, 0, int(0.02 * self.sr))
            tone[-len(fade):] *= fade
            sd.play(tone.astype(np.float32), self.sr)
            sd.wait()
        except Exception as e:
            logger.warning(f"⚠️ Ошибка воспроизведения звука: {e}")
    
    def recording_started(self) -> None:
        self._beep(880, 0.1)  # высокий короткий
    
    def recording_stopped(self) -> None:
        self._beep(440, 0.15)  # низкий
    
    def error(self) -> None:
        self._beep(220, 0.3)