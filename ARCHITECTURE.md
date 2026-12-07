# Архитектура speech-to-text

Приложение построено по принципам Clean Architecture и использует интерфейсы (ports) для изоляции доменной логики от конкретных библиотек и ОС.

## Слои приложения

```mermaid
flowchart TB
    UI["Presentation<br/>PyQt6, tray, overlays"]
    CORE["Core<br/>application root, DI, recording modes"]
    APP["Application<br/>use cases, orchestration"]
    DOMAIN["Domain<br/>entities, value objects, ports, events"]
    INFRA["Infrastructure<br/>Whisper, Silero, LanguageTool,<br/>clipboard, keyboard, persistence"]

    UI --> CORE
    UI --> APP
    CORE --> APP
    CORE --> INFRA
    APP --> DOMAIN
    INFRA --> DOMAIN
```

Зависимости основного потока направлены внутрь к доменному слою:

```mermaid
flowchart LR
    UI["Presentation"] --> APP["Application"]
    CORE["Core"] --> APP
    CORE --> INFRA["Infrastructure"]
    APP --> DOMAIN["Domain"]
    INFRA --> DOMAIN
```

## Структура проекта

```text
speech-to-text/
├── core/                  Application root и composition root
├── presentation/          PyQt6, tray и индикатор записи
├── application/           Use cases и оркестрация
├── domain/                Бизнес-сущности и абстракции
├── infrastructure/        Whisper, VAD, конфигурация и адаптеры ОС
├── plugins/               Расширения приложения
├── tests/                 Юнит-тесты и тесты компонентов
├── main.py                Точка входа
└── settings.yaml          Пользовательская конфигурация
```

## Основные компоненты

| Слой | Назначение | Основные файлы |
|---|---|---|
| Presentation | GUI, системный трей и индикатор записи | `presentation/gui/main_window.py`, `presentation/gui/tray_icon.py`, `presentation/overlays/recording_indicator.py` |
| Core | Запуск приложения, DI-контейнер и режимы записи | `core/app.py`, `core/di_container.py`, `core/recorder.py` |
| Application | Сценарии транскрибации, обработки и вставки текста | `application/services/app_service.py`, `application/use_cases/` |
| Domain | Сущности, value objects, доменные события и порты | `domain/entities/`, `domain/value_objects/`, `domain/ports/`, `domain/events/` |
| Infrastructure | Конкретные реализации внешних зависимостей | `infrastructure/adapters/`, `infrastructure/persistence/` |

## Поток обработки

```mermaid
sequenceDiagram
    participant Mic as Микрофон
    participant Core as Core recorder
    participant App as AppService
    participant Whisper as Whisper adapter
    participant Text as Text processor
    participant OS as Clipboard / keyboard

    Mic->>Core: Аудиопоток
    Core->>App: Массив PCM
    App->>Whisper: Transcribe
    Whisper-->>App: TranscriptionResult
    App->>Text: Обработка текста
    Text-->>App: Результат или команда
    App->>OS: Вставка текста
```

## Интеграция через порты

Домен не импортирует Whisper, PyQt6, sounddevice или системный реестр. Вместо этого он определяет интерфейсы в `domain/ports/`:

- `TranscriberPort` - распознавание аудио;
- `VADPort` - поиск голосовой активности;
- `SpellCheckerPort` - проверка орфографии;
- `TextInjectorPort` - вставка текста;
- `ConfigPort` - чтение конфигурации;
- `MetricsPort` - сохранение статистики;
- `SoundNotificationPort` и `VisualNotificationPort` - уведомления.

Конкретные реализации находятся в `infrastructure/adapters/` и `infrastructure/persistence/`. Связи создаются в `core/di_container.py`.

## Правила изменения архитектуры

1. Новая внешняя зависимость получает порт в `domain/ports/`.
2. Конкретная реализация создаётся в `infrastructure/`.
3. Бизнес-сценарий реализуется в `application/use_cases/`.
4. Реализация регистрируется в `DIContainer`.
5. GUI не содержит бизнес-логику обработки текста и распознавания.

## Тестирование

- `tests/unit/` - тесты домена, use cases, адаптеров и presentation-компонентов;
- `tests/conftest.py` - общие mock-фикстуры;
- CI запускает весь набор тестов на Windows через GitHub Actions.
