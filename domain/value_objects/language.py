"""Value Object: язык распознавания."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Language:
    """Неизменяемый объект языка."""
    code: str
    name: str
    
    @classmethod
    def russian(cls) -> "Language":
        return cls("ru", "Russian")
    
    @classmethod
    def english(cls) -> "Language":
        return cls("en", "English")
    
    @classmethod
    def from_code(cls, code: str) -> "Language":
        """Создаёт язык по коду (ru, en, и т.д.)."""
        mapping = {
            "ru": cls.russian(),
            "en": cls.english(),
        }
        return mapping.get(code, cls(code, code.upper()))
    
    def __str__(self) -> str:
        return self.code