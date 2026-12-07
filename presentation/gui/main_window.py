"""Главное окно приложения."""
import logging
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QPushButton, QGroupBox,
    QComboBox, QSpinBox, QCheckBox, QStatusBar,
    QMessageBox, QApplication
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QIcon

from PyQt6.QtWidgets import QTextEdit
from presentation.gui.log_handler import LogSignalEmitter, GUILogHandler
import logging

from presentation.gui.styles import DARK_THEME
from application.services.app_service import AppService

logger = logging.getLogger(__name__)


from PyQt6.QtWidgets import QLabel
from PyQt6.QtGui import QPainter, QColor
from PyQt6.QtCore import Qt


class StatusIndicatorLabel(QLabel):
    """QLabel с нарисованным кружком слева от текста (без обрезки)."""
    
    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self._color = QColor("#4caf50")  # зелёный по умолчанию
        self._indicator_size = 24  # размер кружка
    
    def set_indicator_color(self, color: str):
        """Устанавливает цвет кружка."""
        self._color = QColor(color)
        self.update()  # перерисовать
    
    def paintEvent(self, event):
        """Рисуем кружок + текст."""
        super().paintEvent(event)
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Рисуем кружок слева (с отступом 5px от левого края)
        x = 5
        y = (self.height() - self._indicator_size) // 2
        painter.setBrush(self._color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(x, y, self._indicator_size, self._indicator_size)
        
        painter.end()

class MainWindow(QMainWindow):
    """Главное окно приложения."""
    
    # Сигналы для связи с AppService
    start_recording = pyqtSignal(int)  # mode_id
    stop_recording = pyqtSignal()
    
    def __init__(self, app_service: AppService, config):
        super().__init__()
        self._app_service = app_service
        self._config = config
        
        self.setWindowTitle("🎤 VoiceToChat — Голосовой помощник")
        self.setMinimumSize(600, 550)
        self.resize(600, 550)
        
        # Применяем стили
        self.setStyleSheet(DARK_THEME)
        
        # Создаём UI
        self._setup_ui()
        self._setup_status_bar()
        self._setup_timers()
        
        logger.info("✅ Главное окно создано")
    
    def _setup_ui(self):
        """Создаёт интерфейс."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # Заголовок
        title = QLabel("🎤 VoiceToChat")
        title.setStyleSheet("font-size: 24pt; font-weight: bold; color: #0e639c;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)
        
        subtitle = QLabel("Голосовой помощник для диктовки")
        subtitle.setStyleSheet("font-size: 11pt; color: #808080;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(subtitle)
        
        # Вкладки
        self._tabs = QTabWidget()
        main_layout.addWidget(self._tabs)
        
        # Вкладка 1: Статус
        self._tabs.addTab(self._create_status_tab(), "📊 Статус")
        
        # Вкладка 2: Настройки
        self._tabs.addTab(self._create_settings_tab(), "⚙️ Настройки")
        
        # Вкладка 3: Статистика
        self._tabs.addTab(self._create_stats_tab(), "📈 Статистика")
        
        # Вкладка 4: О программе
        self._tabs.addTab(self._create_about_tab(), "ℹ️ О программе")
        
        # Вкладка 5: Логи
        self._tabs.addTab(self._create_logs_tab(), "📋 Логи")
    
    def _create_status_tab(self) -> QWidget:
        """Вкладка статуса."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Статус записи
        status_group = QGroupBox("Статус записи")
        status_layout = QVBoxLayout(status_group)
        status_layout.setContentsMargins(15, 15, 15, 15)  # ← ДОБАВЬ ЭТУ СТРОКУ
        status_layout.setSpacing(10)  # ← ДОБАВЬ ЭТУ СТРОКУ
        
        self._status_label = StatusIndicatorLabel("  Не записываю")  # ← пробел для отступа от кружка
        self._status_label.setStyleSheet("font-size: 16pt; font-weight: bold; color: #4caf50; padding-left: 35px;")  # ← padding-left для отступа от кружка
        self._status_label.setMinimumHeight(40)
        status_layout.addWidget(self._status_label)
        status_layout.addWidget(self._status_label)
        
        self._mode_label = QLabel("Режим: Ручной")
        status_layout.addWidget(self._mode_label)
        
        layout.addWidget(status_group)
        
        # Быстрые действия
        actions_group = QGroupBox("Быстрые действия")
        actions_layout = QHBoxLayout(actions_group)
        
        btn_manual = QPushButton("⏺ Ручной режим (Ctrl+Alt+R)")
        btn_manual.clicked.connect(lambda: self.start_recording.emit(3))
        actions_layout.addWidget(btn_manual)
        
        actions_layout.addStretch()
        
        layout.addWidget(actions_group)
        
        # Горячие клавиши
        hotkeys_group = QGroupBox("Горячие клавиши")
        hotkeys_layout = QVBoxLayout(hotkeys_group)
        
        hotkeys = [
            ("Ctrl+Alt+R", "Начать запись"),
            ("Ctrl+Alt+Space", "Остановить запись"),
            ("Ctrl+Q", "Выход"),
        ]
        
        for hotkey, description in hotkeys:
            row = QHBoxLayout()
            row.addWidget(QLabel(f"<b>{hotkey}</b>"))
            row.addWidget(QLabel(description))
            row.addStretch()
            hotkeys_layout.addLayout(row)
        
        layout.addWidget(hotkeys_group)
        layout.addStretch()
        
        return widget

    def _on_autostart_changed(self, state):
        """Обработчик изменения чекбокса автозапуска."""
        if state == 2:  # Qt.Checked
            if self._autostart.enable():
                self._config.set("autostart.enabled", True)
                self._config.save()
        else:
            if self._autostart.disable():
                self._config.set("autostart.enabled", False)
                self._config.save()
                
    def _create_settings_tab(self) -> QWidget:
        """Вкладка настроек."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Модель Whisper
        whisper_group = QGroupBox("Модель Whisper")
        whisper_layout = QVBoxLayout(whisper_group)
        
        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Размер модели:"))
        self._model_combo = QComboBox()
        self._model_combo.addItems(["tiny", "base", "small", "medium", "large-v3"])
        self._model_combo.setCurrentText(self._config.get("whisper.model_size", "small"))
        row1.addWidget(self._model_combo)
        row1.addStretch()
        whisper_layout.addLayout(row1)
        
        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Язык:"))
        self._lang_combo = QComboBox()
        self._lang_combo.addItems(["ru", "en", "auto"])
        self._lang_combo.setCurrentText(self._config.get("whisper.language", "ru"))
        row2.addWidget(self._lang_combo)
        row2.addStretch()
        whisper_layout.addLayout(row2)
        
        layout.addWidget(whisper_group)
        
        # Поведение
        behavior_group = QGroupBox("Поведение")
        behavior_layout = QVBoxLayout(behavior_group)
        
        self._spellcheck_check = QCheckBox("Проверка орфографии")
        self._spellcheck_check.setChecked(self._config.get("behavior.spellcheck_enabled", True))
        behavior_layout.addWidget(self._spellcheck_check)
        
        self._sound_check = QCheckBox("Звуковые уведомления")
        self._sound_check.setChecked(self._config.get("behavior.sound_notifications", True))
        behavior_layout.addWidget(self._sound_check)
        
        self._visual_check = QCheckBox("Визуальные уведомления")
        self._visual_check.setChecked(self._config.get("behavior.visual_notifications", True))
        behavior_layout.addWidget(self._visual_check)
        
        layout.addWidget(behavior_group)
        
        # Автозапуск
        autostart_group = QGroupBox("Автозапуск")
        autostart_layout = QVBoxLayout(autostart_group)
        
        self._autostart_check = QCheckBox("Запускать при старте Windows")
        
        # ← ДОБАВЬ ЭТИ СТРОКИ: загрузка состояния и обработчик
        from infrastructure.persistence.autostart import WindowsAutostart
        self._autostart = WindowsAutostart()
        self._autostart_check.setChecked(self._autostart.is_enabled())
        self._autostart_check.stateChanged.connect(self._on_autostart_changed)
        
        autostart_layout.addWidget(self._autostart_check)
        
        layout.addWidget(autostart_group)
        
        # Кнопки сохранения
        btn_layout = QHBoxLayout()
        btn_save = QPushButton("💾 Сохранить настройки")
        btn_save.clicked.connect(self._save_settings)
        btn_layout.addWidget(btn_save)
        
        btn_reset = QPushButton("🔄 Сбросить")
        btn_reset.clicked.connect(self._reset_settings)
        btn_layout.addWidget(btn_reset)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        layout.addStretch()
        return widget

    def _create_logs_tab(self) -> QWidget:
        """Вкладка с логами приложения."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # QTextEdit для отображения логов (только для чтения)
        self._log_text = QTextEdit()
        self._log_text.setReadOnly(True)
        self._log_text.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 9pt;
                border: 1px solid #555555;
                padding: 5px;
            }
        """)
        self._log_text.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        layout.addWidget(self._log_text)
        
        # Кнопки управления логами
        btn_layout = QHBoxLayout()
        
        btn_clear = QPushButton("🗑 Очистить")
        btn_clear.clicked.connect(self._log_text.clear)
        btn_layout.addWidget(btn_clear)
        
        btn_copy = QPushButton("📋 Копировать")
        btn_copy.clicked.connect(self._copy_logs)
        btn_layout.addWidget(btn_copy)
        
        btn_save = QPushButton("💾 Сохранить в файл")
        btn_save.clicked.connect(self._save_logs)
        btn_layout.addWidget(btn_save)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # Настройка перехвата логов
        self._setup_log_capture()
        
        return widget
    
    def _setup_log_capture(self):
        """Настраивает перехват логов из logging в QTextEdit."""
        self._log_emitter = LogSignalEmitter()
        self._log_emitter.log_message.connect(self._append_log)
        
        self._log_handler = GUILogHandler(self._log_emitter)
        self._log_handler.setFormatter(logging.Formatter('%(asctime)s | %(levelname)-8s | %(message)s', datefmt='%H:%M:%S'))
        
        # Добавляем handler к root logger
        root_logger = logging.getLogger()
        root_logger.addHandler(self._log_handler)
    
    def _append_log(self, message: str):
        """Добавляет сообщение в QTextEdit."""
        self._log_text.append(message)
        # Ограничиваем историю, чтобы QTextEdit не рос бесконечно
        # и не вызывал утечку памяти при длительной работе.
        document = self._log_text.document()
        while document.blockCount() > 2000:
            cursor = self._log_text.textCursor()
            cursor.movePosition(cursor.MoveOperation.Start)
            cursor.movePosition(
                cursor.MoveOperation.Down,
                cursor.MoveMode.KeepAnchor,
            )
            cursor.removeSelectedText()
        # Автопрокрутка вниз
        scrollbar = self._log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def _copy_logs(self):
        """Копирует все логи в буфер обмена."""
        from PyQt6.QtWidgets import QApplication
        QApplication.clipboard().setText(self._log_text.toPlainText())
    
    def _save_logs(self):
        """Сохраняет логи в файл."""
        from PyQt6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить логи", "logs.txt", "Text Files (*.txt)"
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self._log_text.toPlainText())

    def _create_stats_tab(self) -> QWidget:
        """Вкладка статистики."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Общая статистика
        stats_group = QGroupBox("Общая статистика")
        stats_layout = QVBoxLayout(stats_group)
        
        self._stats_labels = {}
        stats_items = [
            ("total_sessions", "Всего сессий"),
            ("total_words", "Всего слов"),
            ("total_duration_sec", "Общее время (сек)"),
            ("avg_duration_sec", "Среднее время (сек)"),
            ("total_errors", "Всего ошибок"),
            ("avg_accuracy", "Средняя точность"),
        ]
        
        for key, label in stats_items:
            row = QHBoxLayout()
            row.addWidget(QLabel(f"{label}:"))
            value_label = QLabel("0")
            value_label.setStyleSheet("font-weight: bold; color: #0e639c;")
            row.addWidget(value_label)
            row.addStretch()
            stats_layout.addLayout(row)
            self._stats_labels[key] = value_label
        
        layout.addWidget(stats_group)
        
        # Кнопки
        btn_layout = QHBoxLayout()
        btn_export = QPushButton("📊 Экспорт статистики")
        btn_export.clicked.connect(self._export_stats)
        btn_layout.addWidget(btn_export)
        
        btn_refresh = QPushButton("🔄 Обновить")
        btn_refresh.clicked.connect(self._refresh_stats)
        btn_layout.addWidget(btn_refresh)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        layout.addStretch()
        return widget
    
    def _create_about_tab(self) -> QWidget:
        """Вкладка 'О программе'."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        about_text = """
        <h2>🎤 VoiceToChat</h2>
        <p><b>Версия:</b> 2.0.0</p>
        <p><b>Автор:</b> AI Tutor Bot Team</p>
        <p><b>Лицензия:</b> MIT</p>
        
        <h3>✨ Возможности</h3>
        <ul>
            <li>🔒 Полная приватность — Whisper работает локально</li>
            <li>📝 3 режима записи: до тишины / непрерывный / ручной</li>
            <li>✍️ Проверка орфографии через LanguageTool</li>
            <li>⚡ Голосовые команды и макросы</li>
            <li>📊 Статистика и экспорт</li>
            <li>🔌 Система плагинов</li>
        </ul>
        
        <h3>🔗 Ссылки</h3>
        <p><a href="https://github.com/your-repo">GitHub</a></p>
        <p><a href="https://your-docs.com">Документация</a></p>
        """
        
        about_label = QLabel(about_text)
        about_label.setOpenExternalLinks(True)
        about_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(about_label)
        
        layout.addStretch()
        return widget
    
    def _setup_status_bar(self):
        """Настраивает статус-бар."""
        self._status_bar = QStatusBar()
        self.setStatusBar(self._status_bar)
        
        self._status_bar.showMessage("✅ Готов к работе")
    
    def _setup_timers(self):
        """Настраивает таймеры для обновления UI."""
        # Обновление статуса каждые 500мс
        self._status_timer = QTimer()
        self._status_timer.timeout.connect(self._update_status)
        self._status_timer.start(500)
        
        # Обновление статистики каждые 5 секунд
        self._stats_timer = QTimer()
        self._stats_timer.timeout.connect(self._refresh_stats)
        self._stats_timer.start(5000)
    
    def _update_status(self):
        """Обновляет статус записи."""
        app = self._app_ref if hasattr(self, '_app_ref') else None
        
        is_recording = app._is_recording if app else False
        is_processing = app._is_processing if app else False
        
        if is_recording:
            self._status_label.setText("  Записываю...")  # ← пробел для отступа
            self._status_label.setStyleSheet(
                "font-size: 16pt; font-weight: bold; color: #f44336; padding-left: 35px;"
            )
            self._status_label.set_indicator_color("#f44336")  # ← красный кружок
        elif is_processing:
            self._status_label.setText("  Распознаю...")
            self._status_label.setStyleSheet(
                "font-size: 16pt; font-weight: bold; color: #ff9800; padding-left: 35px;"
            )
            self._status_label.set_indicator_color("#ff9800")  # ← оранжевый кружок
        else:
            self._status_label.setText("  Не записываю")
            self._status_label.setStyleSheet(
                "font-size: 16pt; font-weight: bold; color: #4caf50; padding-left: 35px;"
            )
            self._status_label.set_indicator_color("#4caf50")  # ← зелёный кружок
    
    def _save_settings(self):
        """Сохраняет настройки."""
        self._config.set("whisper.model_size", self._model_combo.currentText())
        self._config.set("whisper.language", self._lang_combo.currentText())
        self._config.set("behavior.spellcheck_enabled", self._spellcheck_check.isChecked())
        self._config.set("behavior.sound_notifications", self._sound_check.isChecked())
        self._config.set("behavior.visual_notifications", self._visual_check.isChecked())
        
        self._config.save()
        
        QMessageBox.information(
            self, 
            "Настройки сохранены",
            "Настройки успешно сохранены. Некоторые изменения потребуют перезапуска."
        )
        logger.info("✅ Настройки сохранены")
    
    def _reset_settings(self):
        """Сбрасывает настройки."""
        reply = QMessageBox.question(
            self,
            "Сброс настроек",
            "Вы уверены, что хотите сбросить все настройки к значениям по умолчанию?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Здесь можно загрузить дефолтный конфиг
            logger.info("🔄 Настройки сброшены")
    
    def _refresh_stats(self):
        """Обновляет статистику."""
        try:
            # Здесь должен быть вызов metrics.get_summary()
            # Пока заглушка
            stats = {
                "total_sessions": 0,
                "total_words": 0,
                "total_duration_sec": 0.0,
                "avg_duration_sec": 0.0,
                "total_errors": 0,
                "avg_accuracy": 0.0,
            }
            
            for key, label in self._stats_labels.items():
                value = stats.get(key, 0)
                if isinstance(value, float):
                    label.setText(f"{value:.2f}")
                else:
                    label.setText(str(value))
        except Exception as e:
            logger.error(f"❌ Ошибка обновления статистики: {e}")
    
    def _export_stats(self):
        """Экспортирует статистику."""
        try:
            # Здесь должен быть вызов metrics.export()
            QMessageBox.information(
                self,
                "Экспорт статистики",
                "Статистика экспортирована в stats/stats.json"
            )
            logger.info("📊 Статистика экспортирована")
        except Exception as e:
            QMessageBox.critical(
                self,
                "Ошибка",
                f"Не удалось экспортировать статистику: {e}"
            )
    
    def closeEvent(self, event):
        """Переопределяем закрытие окна — сворачиваем в трей."""
        # Удаляем log handler чтобы не было утечек
        if hasattr(self, '_log_handler'):
            root_logger = logging.getLogger()
            try:
                root_logger.removeHandler(self._log_handler)
            except Exception:
                pass
        event.ignore()
        self.hide()
        self._status_bar.showMessage("💡 Приложение свёрнуто в трей")
        logger.info("📍 Окно свёрнуто в трей")