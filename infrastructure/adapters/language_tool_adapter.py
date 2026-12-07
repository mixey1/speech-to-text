"""Адаптер для LanguageTool."""
import logging
from typing import List, Optional, Tuple
from domain.ports.spell_checker_port import SpellCheckerPort

logger = logging.getLogger(__name__)


class LazyLanguageToolAdapter(SpellCheckerPort):
    """Ленивая загрузка LanguageTool — загружает только при первом использовании."""
    
    def __init__(self, language: str = "ru"):
        self._language = language
        self._adapter: Optional[LanguageToolAdapter] = None
    
    def check(self, text: str) -> str:
        if self._adapter is None:
            logger.info("🔄 Первая проверка орфографии — загружаю LanguageTool...")
            try:
                self._adapter = LanguageToolAdapter(self._language)
            except Exception as e:
                logger.warning(f"⚠️ LanguageTool недоступен: {e}")
                self._adapter = NoopSpellChecker()
        return self._adapter.check(text)
    
    def get_errors(self, text: str) -> List[Tuple[str, str, str]]:
        if self._adapter is None:
            return []
        return self._adapter.get_errors(text)
    
    def close(self) -> None:
        if self._adapter:
            self._adapter.close()

            
class LanguageToolAdapter(SpellCheckerPort):
    """Адаптер для LanguageTool (локально, требует Java)."""
    
    def __init__(self, language: str = "ru"):
        try:
            import language_tool_python
            self._tool = language_tool_python.LanguageTool(language)
        except ImportError:
            raise RuntimeError(
                "language_tool_python не установлен. "
                "Выполните: pip install language-tool-python"
            )
    
    def check(self, text: str) -> str:
        """Возвращает исправленный текст."""
        if not text.strip():
            return text
        try:
            import language_tool_python
            matches = self._tool.check(text)
            return language_tool_python.utils.correct(text, matches)
        except Exception as e:
            logger.warning(f"⚠️ Ошибка проверки: {e}")
            return text
    
    def get_errors(self, text: str) -> List[Tuple[str, str, str]]:
        """Возвращает список ошибок."""
        try:
            matches = self._tool.check(text)
            return [(m.context, m.message, m.category) for m in matches]
        except Exception:
            return []
    
    def close(self) -> None:
        """Освобождает ресурсы."""
        try:
            self._tool.close()
        except Exception:
            pass


class NoopSpellChecker(SpellCheckerPort):
    """Заглушка, если LanguageTool недоступен."""
    
    def check(self, text: str) -> str:
        return text
    
    def get_errors(self, text: str) -> List[Tuple[str, str, str]]:
        return []
    
    def close(self) -> None:
        pass