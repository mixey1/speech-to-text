"""Системный трей."""
import logging
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu, QApplication
from PyQt6.QtGui import QIcon, QAction, QPixmap, QPainter, QColor
from PyQt6.QtCore import pyqtSignal, QObject

logger = logging.getLogger(__name__)


class TrayIcon(QObject):
    """Иконка в системном трее."""
    
    show_window = pyqtSignal()
    exit_app = pyqtSignal()
    start_recording = pyqtSignal(int)  # mode_id
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # ← ИСПРАВЛЕНО: Инициализация состояния записи
        self._is_recording = False
        
        # Создаём иконку (используем стандартную)
        self._icon = QIcon.fromTheme("audio-input-microphone")
        if self._icon.isNull():
            # Fallback: создаём простую синюю иконку
            pixmap = QPixmap(32, 32)
            pixmap.fill(QColor(0, 0, 0, 0))
            painter = QPainter(pixmap)
            painter.setBrush(QColor(14, 99, 156))
            painter.drawEllipse(4, 4, 24, 24)
            painter.end()
            self._icon = QIcon(pixmap)
        
        self._tray = QSystemTrayIcon(self._icon, parent)
        self._tray.setToolTip("VoiceToChat — Голосовой помощник")
        
        # Создаём меню
        self._setup_menu()
        
        # Подключаем сигналы
        self._tray.activated.connect(self._on_activated)
        
        # Показываем иконку
        self._tray.show()
        
        logger.info("✅ Системный трей создан")
    
    def _setup_menu(self):
        """Создаёт контекстное меню."""
        menu = QMenu()
        
        action_show = QAction("📺 Показать окно", menu)
        action_show.triggered.connect(self.show_window.emit)
        menu.addAction(action_show)
        
        menu.addSeparator()
        
        action_manual = QAction("⏺ Начать запись (Ctrl+Alt+R)", menu)
        action_manual.triggered.connect(lambda: self.start_recording.emit(3))
        menu.addAction(action_manual)
        
        action_stop = QAction("⏹ Остановить запись (Ctrl+Alt+Space)", menu)
        action_stop.triggered.connect(lambda: self.start_recording.emit(0))  # 0 = стоп
        menu.addAction(action_stop)
        
        menu.addSeparator()
        
        action_exit = QAction("❌ Выход", menu)
        action_exit.triggered.connect(self.exit_app.emit)
        menu.addAction(action_exit)
        
        self._tray.setContextMenu(menu)
    
    def _on_activated(self, reason):
        """Обработчик активации иконки."""
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.show_window.emit()
    
    def set_recording(self, is_recording: bool):
        """Меняет иконку при записи."""
        if self._is_recording == is_recording:
            return  # Состояние не изменилось, ничего не делаем
        
        self._is_recording = is_recording
        
        if is_recording:
            # Красная иконка
            pixmap = QPixmap(32, 32)
            pixmap.fill(QColor(0, 0, 0, 0))
            painter = QPainter(pixmap)
            painter.setBrush(QColor(244, 67, 54))  # Красный
            painter.drawEllipse(4, 4, 24, 24)
            painter.end()
            self._tray.setIcon(QIcon(pixmap))
            self._tray.setToolTip("🔴 VoiceToChat — Записываю...")
        else:
            # Синяя иконка (по умолчанию)
            self._tray.setIcon(self._icon)
            self._tray.setToolTip("VoiceToChat — Голосовой помощник")
    
    def show_message(self, title: str, message: str, timeout: int = 3000):
        """Показывает всплывающее сообщение."""
        self._tray.showMessage(title, message, QSystemTrayIcon.MessageIcon.Information, timeout)
    
    def hide(self):
        """Скрывает иконку."""
        self._tray.hide()
    
    def show(self):
        """Показывает иконку."""
        self._tray.show()