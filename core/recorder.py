"""Три режима записи через паттерн Стратегия (с отладкой VAD)."""
import time
import threading
import logging
import numpy as np
import sounddevice as sd
from abc import ABC, abstractmethod
from typing import Callable, Optional

from infrastructure.persistence.config_loader import ConfigLoader
from domain.ports.vad_port import VADPort

logger = logging.getLogger(__name__)

class RecordingMode(ABC):
    @abstractmethod
    def record(self, stop_check: Callable[[], bool]) -> Optional[np.ndarray]:
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        pass


class SilenceMode(RecordingMode):
    def __init__(self, config: ConfigLoader, vad_model: VADPort):
        self.cfg = config
        self.vad = vad_model

    @property
    def name(self) -> str:
        return "silence"

    def record(self, stop_check: Callable[[], bool]) -> Optional[np.ndarray]:
        self.vad.reset_states()
        sr = self.cfg.get("recording.sample_rate")
        bs = self.cfg.get("recording.block_size")
        threshold = self.cfg.get("recording.speech_threshold")
        silence_dur = self.cfg.get("recording.silence_duration")
        max_sec = self.cfg.get("recording.max_recording_seconds")
        min_sec = self.cfg.get("recording.min_recording_seconds")

        chunks: list[np.ndarray] = []
        silence_start: Optional[float] = None
        speech_started = False
        t0 = time.time()
        last_log = 0

        with sd.InputStream(samplerate=sr, channels=1, dtype="float32", blocksize=bs) as stream:
            while True:
                if stop_check() or time.time() - t0 > max_sec:
                    break
                data, _ = stream.read(bs)
                chunk = data.flatten()
                
                prob = self.vad.detect_speech(chunk, sr)
                
                # ← НОВОЕ: Логируем вероятность речи раз в секунду для отладки
                if time.time() - last_log > 1.0:
                    logger.debug(f"🎤 VAD: prob={prob:.3f}, threshold={threshold}, speech_started={speech_started}")
                    last_log = time.time()
                
                if prob >= threshold:
                    speech_started = True
                    silence_start = None
                    chunks.append(chunk)
                elif speech_started:
                    chunks.append(chunk)
                    if silence_start is None:
                        silence_start = time.time()
                    elif time.time() - silence_start > silence_dur:
                        logger.info(f"⏸ Тишина обнаружена ({silence_dur} сек). Остановка записи.")
                        break

        if not chunks:
            return None

        audio = np.concatenate(chunks)
        if len(audio) / sr < min_sec:
            return None

        tail = int(silence_dur * sr * 0.5)
        if len(audio) > tail:
            audio = audio[:-tail]

        return audio


class ContinuousMode(RecordingMode):
    def __init__(self, config: ConfigLoader):
        self.cfg = config

    @property
    def name(self) -> str:
        return "continuous"

    def record(self, stop_check: Callable[[], bool]) -> Optional[np.ndarray]:
        sr = self.cfg.get("recording.sample_rate")
        bs = self.cfg.get("recording.block_size")
        chunk_dur = self.cfg.get("recording.continuous_chunk_duration")
        n_samples = int(sr * chunk_dur)

        chunks: list[np.ndarray] = []
        with sd.InputStream(samplerate=sr, channels=1, dtype="float32", blocksize=bs) as stream:
            collected = 0
            while collected < n_samples:
                if stop_check():
                    break
                data, _ = stream.read(bs)
                chunks.append(data.flatten())
                collected += bs

        return np.concatenate(chunks) if chunks else None


class ManualMode(RecordingMode):
    """Режим 3: запись с умным завершением (дослушивает конец фразы)."""
    
    def __init__(self, config: ConfigLoader, vad_model=None):
        self.cfg = config
        self.vad = vad_model  # Используем VAD для умного завершения
        self._recording = False
        self._lock = threading.Lock()

    @property
    def name(self) -> str:
        return "manual"

    def start(self) -> None:
        with self._lock:
            self._recording = True

    def stop(self) -> None:
        with self._lock:
            self._recording = False

    def is_active(self) -> bool:
        with self._lock:
            return self._recording

    def record(self, stop_check: Callable[[], bool]) -> Optional[np.ndarray]:
        """Записывает ТОЛЬКО пока stop_check() не вернёт True (по нажатию Ctrl+Alt+Space)."""
        sr = self.cfg.get("recording.sample_rate")
        bs = self.cfg.get("recording.block_size")
        chunks: list[np.ndarray] = []

        with sd.InputStream(samplerate=sr, channels=1, dtype="float32", blocksize=bs) as stream:
            while not stop_check():  # ← ✅ ОСТАНОВКА ТОЛЬКО ПО ГОРЯЧЕЙ КЛАВИШЕ
                data, _ = stream.read(bs)
                chunks.append(data.flatten())

        return np.concatenate(chunks) if chunks else None