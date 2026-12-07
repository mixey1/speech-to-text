"""Кастомный logging.Handler для перенаправления логов в GUI."""
import logging
from PyQt6.QtCore import QObject, pyqtSignal


class LogSignalEmitter(QObject):
    """QObject для отправки логов через Qt-сигналы (потокобезопасно)."""
    log_message = pyqtSignal(str)


class GUILogHandler(logging.Handler):
    """Handler, который отправляет записи логов в Qt-сигнал."""
    
    def __init__(self, emitter: LogSignalEmitter):
        super().__init__()
        self._emitter = emitter
        self.setLevel(logging.DEBUG)
    
    def emit(self, record: logging.LogRecord):
        try:
            msg = self.format(record)
            self._emitter.log_message.emit(msg)
        except Exception:
            self.handleError(record)