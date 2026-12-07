"""Индикатор записи — красный кружок поверх всех окон."""
import logging
from PyQt6.QtWidgets import QWidget, QApplication
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPainter, QColor, QPaintEvent

logger = logging.getLogger(__name__)


class RecordingIndicator(QWidget):
    """Красный пульсирующий кружок в правом верхнем углу."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Настройки окна
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool |
            Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        
        # Размер и позиция
        self.setFixedSize(80, 80)
        self._position_indicator()
        
        # Состояние
        self._is_recording = False
        self._opacity = 1.0
        self._pulse_direction = -1  # -1 = уменьшаем, 1 = увеличиваем
        
        # Таймер пульсации
        self._pulse_timer = QTimer()
        self._pulse_timer.timeout.connect(self._pulse)
        
        logger.info("✅ Индикатор записи создан")
    
    def _position_indicator(self):
        """Позиционирует индикатор в правом верхнем углу."""
        screen = QApplication.primaryScreen()
        if screen:
            geometry = screen.availableGeometry()
            x = geometry.width() - 70
            y = 20
            self.move(x, y)
    
    def set_recording(self, is_recording: bool):
        """Включает/выключает индикатор (логирует только при изменении)."""
        if self._is_recording == is_recording:
            return  # Состояние не изменилось — ничего не делаем
        
        self._is_recording = is_recording
        
        if is_recording:
            self.show()
            self._pulse_timer.start(100)
            self.update()  # ← ДОБАВЬ ЭТУ СТРОКУ
            logger.info("🔴 Индикатор записи включён")
        else:
            self.hide()
            self._pulse_timer.stop()
            self._opacity = 1.0
            self.update()  # ← ДОБАВЬ ЭТУ СТРОКУ
            logger.info("⏸️ Индикатор записи выключен")
    
    def _pulse(self):
        """Анимация пульсации."""
        self._opacity += 0.05 * self._pulse_direction
        
        if self._opacity <= 0.4:
            self._pulse_direction = 1
        elif self._opacity >= 1.0:
            self._pulse_direction = -1
        
        self.update()  # Перерисовываем
    
    def paintEvent(self, event: QPaintEvent):
        """Рисует кружок."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Красный кружок с прозрачностью
        color = QColor(244, 67, 54, int(255 * self._opacity))
        painter.setBrush(color)
        painter.setPen(Qt.PenStyle.NoPen)
        
        # Рисуем круг
        painter.drawEllipse(5, 5, 40, 40)
        
        # Внутренний круг (для эффекта)
        inner_color = QColor(255, 255, 255, int(100 * self._opacity))
        painter.setBrush(inner_color)
        painter.drawEllipse(15, 15, 20, 20)