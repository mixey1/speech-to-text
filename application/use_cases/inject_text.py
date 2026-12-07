"""Use Case: вставка текста."""
from domain.ports.text_injector_port import TextInjectorPort


class InjectTextUseCase:
    """Вставляет текст в активное окно."""
    
    def __init__(self, injector: TextInjectorPort):
        self._injector = injector
    
    def execute(self, text: str, mode: str = "insert") -> None:
        """
        Вставляет текст.
        
        Args:
            text: текст для вставки
            mode: "insert" (Ctrl+V) или "clipboard" (только буфер)
        """
        if not text:
            return
        
        self._injector.inject(text)