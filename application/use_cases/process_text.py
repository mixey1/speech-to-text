"""Use Case: обработка текста."""
from typing import Dict, Any, Optional
from domain.ports.spell_checker_port import SpellCheckerPort


class ProcessTextUseCase:
    """Обрабатывает текст: замены, проверка орфографии, команды."""
    
    def __init__(
        self,
        spell_checker: Optional[SpellCheckerPort],
        replacements: list,
        commands: dict,
        macros: dict,
        bot_commands: dict,
        spellcheck_enabled: bool = True,
    ):
        self._spell_checker = spell_checker
        self._replacements = replacements
        self._commands = commands
        self._macros = macros
        self._bot_commands = bot_commands
        self._spellcheck_enabled = spellcheck_enabled
    
    def execute(self, text: str) -> Dict[str, Any]:
        """
        Обрабатывает текст.
        
        Returns:
            {
                "result": str | None,
                "handled_as": str,
                "errors": list,
                "errors_found": int,
            }
        """
        import re
        from difflib import SequenceMatcher
        
        context: Dict[str, Any] = {
            "result": None,
            "handled_as": None,
            "errors": [],
            "errors_found": 0,
        }
        
        text = text.strip()
        
        # 1. Проверка макросов
        macro_value = next(
            (value for key, value in self._macros.items() if key.lower() == text.lower()),
            None,
        )
        if macro_value is not None:
            context["handled_as"] = "macro"
            context["result"] = macro_value
            return context
        
        # 2. Проверка команд бота
        if text.lower() in {k.lower(): v for k, v in self._bot_commands.items()}:
            context["handled_as"] = "bot_command"
            context["result"] = self._bot_commands[text.lower()]
            return context
        
        # 3. Проверка голосовых команд
        if text.lower() in self._commands:
            context["handled_as"] = "command"
            context["result"] = None
            return context
        
        # 4. Применить замены
        for r in self._replacements:
            pattern = re.compile(r["pattern"], re.IGNORECASE)
            text = pattern.sub(r["replacement"], text)
        
        # Убираем лишние пробелы
        text = re.sub(r" {2,}", " ", text)
        text = re.sub(r" ([.,!?;:])", r"\1", text)
        
        # 5. Проверка орфографии
        if self._spellcheck_enabled and self._spell_checker:
            errors = self._spell_checker.get_errors(text)
            context["errors_found"] = len(errors)
            context["errors"] = errors
            text = self._spell_checker.check(text)
        
        context["handled_as"] = "text"
        context["result"] = text
        return context