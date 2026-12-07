"""Автозапуск приложения при старте Windows."""
import sys
import logging
from pathlib import Path

if sys.platform == "win32":
    try:
        import winreg
    except ImportError:
        winreg = None
else:
    winreg = None

logger = logging.getLogger(__name__)


class WindowsAutostart:
    """Управление автозапуском через реестр Windows."""
    
    KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
    APP_NAME = "VoiceToChat"
    
    def __init__(self):
        self._available = sys.platform == "win32"
        self._winreg = winreg
        if self._available and self._winreg is None:
            self._available = False
            logger.warning("⚠️ winreg недоступен")
    
    def is_enabled(self) -> bool:
        """Проверяет, включён ли автозапуск."""
        if not self._available:
            return False
        
        try:
            key = self._winreg.OpenKey(
                self._winreg.HKEY_CURRENT_USER,
                self.KEY_PATH,
                0,
                self._winreg.KEY_READ
            )
            self._winreg.QueryValueEx(key, self.APP_NAME)
            self._winreg.CloseKey(key)
            return True
        except FileNotFoundError:
            return False
        except Exception as e:
            logger.error(f"❌ Ошибка проверки автозапуска: {e}")
            return False
    
    def enable(self) -> bool:
        """Включает автозапуск."""
        if not self._available:
            logger.warning("⚠️ Автозапуск доступен только в Windows")
            return False
        
        try:
            # Получаем путь к исполняемому файлу
            if getattr(sys, 'frozen', False):
                # Запущено как .exe
                exe_path = sys.executable
            else:
                # Запущено как Python-скрипт
                exe_path = f'"{sys.executable}" "{Path(__file__).parent.parent.parent / "main.py"}"'
            
            key = self._winreg.OpenKey(
                self._winreg.HKEY_CURRENT_USER,
                self.KEY_PATH,
                0,
                self._winreg.KEY_SET_VALUE
            )
            self._winreg.SetValueEx(
                key, 
                self.APP_NAME, 
                0, 
                self._winreg.REG_SZ, 
                exe_path
            )
            self._winreg.CloseKey(key)
            
            logger.info(f"✅ Автозапуск включён: {exe_path}")
            return True
        except Exception as e:
            logger.error(f"❌ Ошибка включения автозапуска: {e}")
            return False
    
    def disable(self) -> bool:
        """Выключает автозапуск."""
        if not self._available:
            return False
        
        try:
            key = self._winreg.OpenKey(
                self._winreg.HKEY_CURRENT_USER,
                self.KEY_PATH,
                0,
                self._winreg.KEY_SET_VALUE
            )
            self._winreg.DeleteValue(key, self.APP_NAME)
            self._winreg.CloseKey(key)
            
            logger.info("✅ Автозапуск выключен")
            return True
        except FileNotFoundError:
            logger.info("ℹ️ Автозапуск уже выключен")
            return True
        except Exception as e:
            logger.error(f"❌ Ошибка выключения автозапуска: {e}")
            return False