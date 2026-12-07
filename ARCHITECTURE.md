voice_to_chat/
├── domain/                          # 🧠 Домен (бизнес-логика)
│   ├── entities/
│   │   ├── __init__.py
│   │   ├── transcription.py         # TranscriptionResult
│   │   └── audio.py                 # AudioBuffer
│   ├── value_objects/
│   │   ├── __init__.py
│   │   ├── language.py              # Language (ru, en)
│   │   └── hotkey.py                # Hotkey
│   ├── services/
│   │   ├── __init__.py
│   │   ├── text_processor.py        # Обработка текста (Chain of Responsibility)
│   │   └── spell_checker.py         # Интерфейс + реализация
│   ├── events/
│   │   ├── __init__.py
│   │   └── events.py                # Domain Events
│   └── ports/                       # 🔌 Абстрактные интерфейсы
│       ├── __init__.py
│       ├── transcriber_port.py
│       ├── vad_port.py
│       ├── spell_checker_port.py
│       ├── text_injector_port.py
│       ├── config_port.py
│       ├── metrics_port.py
│       └── notification_port.py
│
├── application/                     # 🎯 Use Cases
│   ├── __init__.py
│   ├── use_cases/
│   │   ├── __init__.py
│   │   ├── record_audio.py
│   │   ├── transcribe.py
│   │   ├── process_text.py
│   │   └── inject_text.py
│   └── services/
│       ├── __init__.py
│       └── app_service.py           # Оркестрация
│
├── infrastructure/                  # 🔧 Инфраструктура
│   ├── adapters/
│   │   ├── __init__.py
│   │   ├── whisper_adapter.py
│   │   ├── silero_vad_adapter.py
│   │   ├── language_tool_adapter.py
│   │   ├── clipboard_adapter.py
│   │   ├── keyboard_adapter.py
│   │   ├── sound_adapter.py
│   │   └── visual_adapter.py
│   ├── persistence/
│   │   ├── __init__.py
│   │   ├── config_loader.py
│   │   ├── metrics_store.py
│   │   └── cache.py
│   └── plugins/
│       ├── __init__.py
│       ├── base.py
│       └── manager.py
│
├── core/                            # ⚙️ Ядро (оркестрация)
│   ├── __init__.py
│   ├── app.py                       # Application root
│   └── di_container.py              # Dependency Injection
│
├── tests/                           # 🧪 Тесты
│   ├── conftest.py
│   ├── unit/
│   │   ├── domain/
│   │   ├── application/
│   │   └── infrastructure/
│   ├── integration/
│   └── e2e/
│
├── main.py                          # Точка входа
├── settings.yaml
├── requirements.txt
├── ARCHITECTURE.md
└── README.md


# 🏛 Архитектура VoiceToChat

## Принципы
- **Clean Architecture** — 4 слоя с зависимостями внутрь
- **Ports & Adapters** — домен изолирован от инфраструктуры
- **Dependency Injection** — все зависимости инжектируются через DI-контейнер
- **Single Responsibility** — каждый класс делает одну вещь
- **Use Cases** — бизнес-логика инкапсулирована в use cases

## Слои

### 1. Domain (Домен) — `domain/`
Чистая бизнес-логика, **БЕЗ внешних зависимостей**.
- `entities/` — сущности (TranscriptionResult, AudioBuffer)
- `value_objects/` — неизменяемые объекты (Language, Hotkey)
- `services/` — доменные сервисы
- `ports/` — **абстрактные интерфейсы** (TranscriberPort, SpellCheckerPort)
- `events/` — доменные события

### 2. Application (Приложения) — `application/`
Use cases, оркестрация бизнес-логики.
- `use_cases/` — сценарии использования (TranscribeUseCase, ProcessTextUseCase)
- `services/` — аппликейшен-сервисы (AppService)

### 3. Infrastructure (Инфраструктура) — `infrastructure/`
Внешние зависимости: Whisper, Silero, LanguageTool.
- `adapters/` — адаптеры к внешним системам (WhisperAdapter, ClipboardAdapter)
- `persistence/` — работа с файлами/БД (ConfigLoader, MetricsStore)
- `plugins/` — система плагинов

### 4. Core (Ядро) — `core/`
Оркестрация и DI.
- `app.py` — главный класс приложения
- `di_container.py` — Dependency Injection Container

## Dependency Rule
Зависимости направлены **внутрь**:


Infrastructure → Application → Domain ← Core

Домен **НЕ знает** о:
- faster-whisper
- Файловой системе
- Буфере обмена
- PyQt6

Всё через интерфейсы (ports).

## Поток данных


[Микрофон] → Recorder → [AudioBuffer]
→ TranscribeUseCase → [TranscriptionResult]
→ ProcessTextUseCase → [Context]
→ InjectTextUseCase → [Активное окно]
→ MetricsPort → [Статистика]



## Тестирование
- **Unit-тесты** — для каждого слоя (покрытие > 80%)
- **Integration-тесты** — для взаимодействия слоёв
- **E2E-тесты** — полный цикл от записи до вставки

## Расширение
Чтобы добавить новую функцию:
1. Определить порт в `domain/ports/`
2. Реализовать use case в `application/use_cases/`
3. Создать адаптер в `infrastructure/adapters/`
4. Зарегистрировать в `DIContainer`


