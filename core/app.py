"""Главный класс приложения с GUI и оригинальной логикой горячих клавиш."""
import sys
import logging
import threading
import time
from pynput import keyboard as kb
from typing import Optional

from core.di_container import DIContainer
from application.services.app_service import AppService

from core.recorder import SilenceMode, ContinuousMode, ManualMode
from infrastructure.adapters.silero_vad_adapter import SileroVADAdapter

from presentation.gui.main_window import MainWindow
from presentation.gui.tray_icon import TrayIcon
from presentation.overlays.recording_indicator import RecordingIndicator

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

logger = logging.getLogger(__name__)

# ==============================================================================
# НИЖЕ — ТОЧНАЯ КОПИЯ ОРИГИНАЛЬНОЙ ЛОГИКИ PYNPUT, КОТОРАЯ РАБОТАЛА
# ==============================================================================

KEY_MAP = {
    "ctrl": kb.Key.ctrl_l,
    "ctrl_l": kb.Key.ctrl_l,
    "ctrl_r": kb.Key.ctrl_r,
    "alt": kb.Key.alt_l,
    "alt_l": kb.Key.alt_l,
    "alt_r": kb.Key.alt_r,
    "shift": kb.Key.shift_l,
    "shift_l": kb.Key.shift_l,
    "shift_r": kb.Key.shift_r,
    "space": kb.Key.space,
    "escape": kb.Key.esc,
    "esc": kb.Key.esc,
    "enter": kb.Key.enter,
    "tab": kb.Key.tab,
}

def parse_hotkey(hotkey_str: str) -> set:
    """Парсит строку 'ctrl+alt+space' в набор виртуальных кодов/объектов клавиш."""
    parts = [p.strip().lower() for p in hotkey_str.split("+")]
    vk_codes = set()
    for part in parts:
        if part in KEY_MAP:
            key_obj = KEY_MAP[part]
            if hasattr(key_obj.value, 'vk'):
                vk_codes.add(key_obj.value.vk)
        elif part == "space":
            vk_codes.add(32)
        elif part in ("enter", "tab", "escape", "esc"):
            special_vk = {"enter": 13, "tab": 9, "escape": 27, "esc": 27}
            vk_codes.add(special_vk[part])
        elif len(part) == 1:
            vk_codes.add(ord(part.upper()))
        else:
            print(f"⚠️ Неизвестная клавиша: {part}")
    return vk_codes

def normalize_key(key):
    """Приводит key к виртуальному коду или объекту для сравнения."""
    if isinstance(key, kb.KeyCode):
        if key.vk is not None:
            return key.vk
        if key.char:
            return ord(key.char.upper())
        return key
    if isinstance(key, kb.Key):
        if hasattr(key.value, 'vk'):
            return key.value.vk
        return key

# ==============================================================================


class VoiceToChatApp:
    def __init__(self, config_path: str = "settings.yaml", start_time: float = None):
        self._start_time = start_time if start_time is not None else time.time()
        self._di = DIContainer(config_path)
        self._app_service = self._di.build()
        self._config = self._di.config
        
        self._vad = None  # ← ЛЕНИВАЯ ЗАГРУЗКА
        self._modes = {
            3: ManualMode(self._config, self._vad),
        }
        self.current_mode_id = 3
        self._is_recording = False
        self._is_processing = False
        self._stop_flag = False
        self._lock = threading.Lock()
        self._current_keys = set()
        
        # Парсим горячие клавиши ОРИГИНАЛЬНЫМ способом
        hk = self._config.get("hotkeys")
        hk = self._config.get("hotkeys")
        self._hotkeys = {
            "manual": parse_hotkey(hk.get("manual", "ctrl+alt+r")),
            "stop_manual": parse_hotkey(hk.get("stop_manual", "ctrl+alt+space")),
            "export_stats": parse_hotkey(hk.get("export_stats", "ctrl+shift+e")),
            "exit": parse_hotkey(hk.get("exit", "ctrl+q")),
        }
        
        # Отладка: показываем, как распарсились клавиши
        logger.debug("🔧 Отладка: распарсенные горячие клавиши:")
        for name, vk_set in self._hotkeys.items():
            logger.debug(f"  {name}: {hk.get(name)} → {vk_set}")
        
        self._qt_app: Optional[QApplication] = None
        self._main_window: Optional[MainWindow] = None
        self._tray: Optional[TrayIcon] = None
        self._indicator: Optional[RecordingIndicator] = None

    def run(self) -> int:
        logger.info("🎤 VoiceToChat запускается...")
        self._qt_app = QApplication(sys.argv)
        self._qt_app.setQuitOnLastWindowClosed(False)
        
        self._main_window = MainWindow(self._app_service, self._config)
        self._main_window._app_ref = self
        self._main_window.start_recording.connect(self._spawn)
        
        self._tray = TrayIcon()
        self._tray.show_window.connect(self._show_window)
        self._tray.exit_app.connect(self._exit_app)
        self._tray.start_recording.connect(self._spawn)
        
        self._indicator = RecordingIndicator()
        
        self._keyboard_thread = threading.Thread(target=self._start_keyboard_listener, daemon=True)
        self._keyboard_thread.start()
        
        self._status_timer = QTimer()
        self._status_timer.timeout.connect(self._update_indicator_status)
        self._status_timer.start(200)
        
        self._main_window.show()
        
        # ← НОВОЕ: Запускаем предзагрузку VAD в фоне, чтобы не блокировать GUI
        threading.Thread(target=self._prewarm_vad, daemon=True).start()
        
        import time
        elapsed = time.time() - self._start_time
        logger.info(f"✅ Приложение готово к работе (запуск занял {elapsed:.2f} сек)")
        return self._qt_app.exec()

    def _start_keyboard_listener(self):
        with kb.Listener(on_press=self.on_press, on_release=self.on_release) as listener:
            listener.join()

    def on_press(self, key):
        """Обработчик нажатия клавиши."""
        self._current_keys.add(key)
        try:
            # Во время записи или распознавания игнорируем новый запуск:
            # это не позволит бросить новое аудио, пока Whisper занят.
            if self._is_recording or self._is_processing:
                if self._is_recording and self._check_hotkey(self._hotkeys["stop_manual"]):
                    logger.info("🔥 Сработала: stop_manual")
                    self._stop_manual()
                return

            # Если запись уже идёт — только stop_manual
            # Если НЕ записываем — только manual
            if self._check_hotkey(self._hotkeys["manual"]):
                logger.info("🔥 Сработала: manual")
                self._spawn(3)
            elif self._check_hotkey(self._hotkeys["exit"]):
                logger.info("👋 Выход...")
                return False
        except Exception as e:
            logger.warning(f"⚠️ Ошибка в on_press: {e}")

    def on_release(self, key):
        """Оригинальный обработчик отпускания клавиши."""
        self._current_keys.discard(key)

    def _check_hotkey(self, expected: set) -> bool:
        """Проверяет, нажаты ли все нужные клавиши."""
        normalized = {normalize_key(k) for k in self._current_keys}
        return expected.issubset(normalized)

    def _switch_mode(self, mode_id: int) -> None:
        if mode_id in self._modes:
            self.current_mode_id = mode_id
            logger.info(f"🔀 Режим {mode_id}: {self._modes[mode_id].name}")

    def _stop_manual(self) -> None:
        """Останавливает запись и сбрасывает флаг."""
        with self._lock:
            self._stop_flag = True
            if self.current_mode_id == 3:
                self._modes[3].stop()
            self._current_keys.clear()
        logger.info("⏹ Остановка записи")

    def _spawn(self, mode_id: int) -> None:
        """Запускает запись в отдельном потоке."""
        with self._lock:
            if self._is_recording or self._is_processing:
                logger.warning("⏳ Запись или распознавание ещё выполняются, игнорирую запуск...")
                return
        self.current_mode_id = mode_id
        self._current_keys.clear()  # Очищаем залипшие клавиши
        threading.Thread(
            target=self._record_and_process, args=(mode_id,), daemon=True
        ).start()

    def _record_and_process(self, mode_id: int):
        """Запись в ручном режиме."""
        import threading
        logger.info(f"🎙 [_record_and_process] Запуск (thread={threading.current_thread().name}, mode_id={mode_id})")
        
        if self._vad is None:
            logger.info("🔄 Первая запись — загружаю Silero VAD...")
            from infrastructure.adapters.silero_vad_adapter import SileroVADAdapter
            self._vad = SileroVADAdapter()
            if 3 in self._modes:
                self._modes[3].vad = self._vad

        with self._lock:
            if self._is_recording:
                logger.warning("⏳ Уже записываю, игнорирую нажатие...")
                return
            self._is_recording = True
            self._stop_flag = False

        try:
            mode = self._modes[3]
            logger.info(f"🎙 [1/4] Запись началась (ручной режим)")

            manual_mode: ManualMode = mode
            manual_mode.start()
            audio = mode.record(lambda: self._stop_flag or not manual_mode.is_active())
            manual_mode.stop()

            logger.info("⏹ [2/4] Запись остановлена")

            if audio is None or len(audio) == 0:
                logger.warning("❌ [3/4] Аудио пустое или слишком короткое")
                with self._lock:
                    self._is_recording = False
                return

            duration_sec = len(audio) / self._config.get("recording.sample_rate", 16000)
            logger.info(f"✅ [3/4] Аудио получено: {duration_sec:.2f} сек. Начинаю распознавание...")

            # ← УСТАНАВЛИВАЕМ ФЛАГ ОБРАБОТКИ
            with self._lock:
                self._is_processing = True

            self._app_service.process_audio(
                audio=audio,
                mode_name=mode.name,
                language=None
            )
            
            logger.info(f"✅ [4/4] Распознавание завершено")

        except Exception as e:
            logger.error(f"❌ КРИТИЧЕСКАЯ ОШИБКА в _record_and_process: {e}", exc_info=True)
        finally:
            with self._lock:
                self._is_recording = False
                self._is_processing = False
            logger.info("⏹ [4/4] Обработка завершена")

    def _update_indicator_status(self):
        """Обновляет статус индикатора (логирует только при изменении)."""
        if self._indicator:
            # Проверяем, изменилось ли состояние
            current_visible = self._indicator.isVisible()
            should_be_visible = self._is_recording
            
            if current_visible != should_be_visible:
                self._indicator.set_recording(self._is_recording)
        
        if self._tray:
            self._tray.set_recording(self._is_recording)

    def _show_window(self):
        if self._main_window:
            self._main_window.show()
            self._main_window.raise_()
            self._main_window.activateWindow()

    def _exit_app(self):
        logger.info("👋 Завершение работы...")
        if self._qt_app:
            self._qt_app.quit()

    def _prewarm_vad(self) -> None:
        """Тихая загрузка Silero VAD в фоновом потоке сразу после старта."""
        try:
            # Небольшая задержка, чтобы дать GUI полностью отрисоваться
            time.sleep(1.5)
            if self._vad is None:
                logger.info("🔄 Фоновая загрузка Silero VAD...")
                from infrastructure.adapters.silero_vad_adapter import SileroVADAdapter
                self._vad = SileroVADAdapter()
                if 3 in self._modes:
                    self._modes[3].vad = self._vad
                logger.info("✅ Silero VAD загружен и готов к мгновенной записи")
        except Exception as e:
            logger.error(f"⚠️ Ошибка фоновой загрузки VAD: {e}")