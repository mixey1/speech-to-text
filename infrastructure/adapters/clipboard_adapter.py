"""Адаптер для вставки через буфер обмена."""
import time
import logging
import pyperclip
import keyboard

from domain.ports.text_injector_port import TextInjectorPort

logger = logging.getLogger(__name__)


class ClipboardAdapter(TextInjectorPort):
    """Вставляет текст через буфер обмена + Ctrl+V."""
    
    def __init__(self, mode: str = "insert"):
        if mode not in ("insert", "clipboard"):
            raise ValueError(f"Неизвестный режим: {mode}")
        self._mode = mode
    
    def inject(self, text: str) -> None:
        """Копирует текст в буфер и (опционально) вставляет."""
        import threading
        logger.info(f"📋 [Clipboard] inject вызван (thread={threading.current_thread().name}): '{text[:50]}'")
        old_clip = pyperclip.paste()
        try:
            pyperclip.copy(text)
            if self._mode == "insert":
                time.sleep(0.05)
                logger.info(f"⌨️ [Clipboard] Эмулирую Ctrl+V...")
                keyboard.send("ctrl+v")
                logger.info(f"✅ [Clipboard] Вставлено: {text[:50]}{'...' if len(text) > 50 else ''}")
            else:
                logger.info(f"📋 [Clipboard] Только в буфер: {text[:50]}{'...' if len(text) > 50 else ''}")
        except Exception as e:
            logger.error(f"❌ [Clipboard] Ошибка вставки: {e}", exc_info=True)
        finally:
            time.sleep(0.3)
            pyperclip.copy(old_clip)
    
    def send_key(self, key: str) -> None:
        """Эмулирует нажатие клавиши."""
        keyboard.send(key)