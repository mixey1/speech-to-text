"""Тесты индикатора записи."""
import pytest
from PyQt6.QtWidgets import QApplication
from presentation.overlays.recording_indicator import RecordingIndicator


@pytest.fixture
def qt_app():
    """Создаёт QApplication для тестов."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


class TestRecordingIndicator:
    def test_initial_state_hidden(self, qt_app):
        indicator = RecordingIndicator()
        assert not indicator.isVisible()
    
    def test_set_recording_true_shows_indicator(self, qt_app):
        indicator = RecordingIndicator()
        indicator.set_recording(True)
        assert indicator.isVisible()
    
    def test_set_recording_false_hides_indicator(self, qt_app):
        indicator = RecordingIndicator()
        indicator.set_recording(True)
        indicator.set_recording(False)
        assert not indicator.isVisible()
    
    def test_pulse_animation(self, qt_app):
        indicator = RecordingIndicator()
        indicator.set_recording(True)
        
        initial_opacity = indicator._opacity
        indicator._pulse()
        
        assert indicator._opacity != initial_opacity