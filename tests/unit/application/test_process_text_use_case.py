"""Тесты use case обработки текста."""
import pytest
from application.use_cases.process_text import ProcessTextUseCase


class TestProcessTextUseCase:
    def test_process_simple_text(self, mock_spell_checker):
        use_case = ProcessTextUseCase(
            spell_checker=mock_spell_checker,
            replacements=[],
            commands={},
            macros={},
            bot_commands={},
        )
        
        context = use_case.execute("привет мир")
        
        assert context["result"] == "привет мир"
        assert context["handled_as"] == "text"
    
    def test_process_with_replacements(self, mock_spell_checker):
        use_case = ProcessTextUseCase(
            spell_checker=mock_spell_checker,
            replacements=[
                {"pattern": r"\bточка\b", "replacement": "."},
            ],
            commands={},
            macros={},
            bot_commands={},
        )
        
        context = use_case.execute("привет точка")
        
        assert context["result"] == "привет."
    
    def test_process_macro(self, mock_spell_checker):
        use_case = ProcessTextUseCase(
            spell_checker=mock_spell_checker,
            replacements=[],
            commands={},
            macros={"приветствие": "Здравствуйте!"},
            bot_commands={},
        )
        
        context = use_case.execute("приветствие")
        
        assert context["handled_as"] == "macro"
        assert context["result"] == "Здравствуйте!"
    
    def test_process_command(self, mock_spell_checker):
        use_case = ProcessTextUseCase(
            spell_checker=mock_spell_checker,
            replacements=[],
            commands={"очистить": {"action": "clear"}},
            macros={},
            bot_commands={},
        )
        
        context = use_case.execute("очистить")
        
        assert context["handled_as"] == "command"
        assert context["result"] is None
    
    def test_process_with_spellcheck(self, mock_spell_checker):
        mock_spell_checker.check.side_effect = lambda text: "исправленный"
        mock_spell_checker.get_errors.return_value = [("тест", "ошибка", "ORTH")]
        
        use_case = ProcessTextUseCase(
            spell_checker=mock_spell_checker,
            replacements=[],
            commands={},
            macros={},
            bot_commands={},
            spellcheck_enabled=True,
        )
        
        context = use_case.execute("тест")
        
        assert context["result"] == "исправленный"
        assert context["errors_found"] == 1
    
    def test_process_spellcheck_disabled(self, mock_spell_checker):
        use_case = ProcessTextUseCase(
            spell_checker=mock_spell_checker,
            replacements=[],
            commands={},
            macros={},
            bot_commands={},
            spellcheck_enabled=False,
        )
        
        context = use_case.execute("тест")
        
        mock_spell_checker.check.assert_not_called()
        assert context["errors_found"] == 0