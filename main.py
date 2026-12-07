"""Точка входа приложения."""
import time
START_TIME = time.time()
import logging
import sys
import ctypes
from core.app import VoiceToChatApp

# --- НОВОЕ: Проверка на вторую копию ---
def is_single_instance() -> bool:
    """Проверяет, запущена ли уже копия программы (только для Windows)."""
    if sys.platform != "win32":
        return True
    
    mutex_name = "Global\\VoiceToChat_Single_Instance_Mutex_2024"
    # Пытаемся создать именованный мьютекс
    mutex = ctypes.windll.kernel32.CreateMutexW(None, False, mutex_name)
    last_error = ctypes.windll.kernel32.GetLastError()
    
    # ERROR_ALREADY_EXISTS = 183
    if last_error == 183:
        return False
    return True

# Настройка логгера
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(message)s',
    datefmt='%H:%M:%S',
    handlers=[logging.StreamHandler()]
)

if __name__ == "__main__":
    if not is_single_instance():
        print("⚠️ Программа уже запущена! Проверьте трей возле часов.")
        # Можно добавить всплывающее уведомление через plyer, если нужно
        sys.exit(1)
        
    app = VoiceToChatApp(config_path="settings.yaml", start_time=START_TIME)
    sys.exit(app.run())