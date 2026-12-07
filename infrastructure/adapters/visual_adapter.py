"""Адаптер для визуальных уведомлений."""
import logging
from domain.ports.notification_port import VisualNotificationPort

logger = logging.getLogger(__name__)


class VisualAdapter(VisualNotificationPort):
    """Системные уведомления через plyer (кросс-платформенно)."""
    
    def __init__(self, enabled: bool = True, app_name: str = "VoiceToChat"):
        self.enabled = enabled
        self.app_name = app_name
        self._has_plyer = False
        
        try:
            from plyer import notification
            self._notification = notification
            self._has_plyer = True
        except ImportError:
            logger.warning("⚠️ plyer не установлен. Визуальные уведомления отключены.")
    
    def notify(self, title: str, message: str, timeout: int = 3) -> None:
        if not self.enabled or not self._has_plyer:
            return
        try:
            self._notification.notify(
                title=title,
                message=message,
                app_name=self.app_name,
                timeout=timeout,
            )
        except Exception as e:
            logger.warning(f"⚠️ Ошибка визуального уведомления: {e}")