# VoiceToChat

VoiceToChat - это настольное приложение для Windows, которое распознаёт речь с помощью faster-whisper, обрабатывает текст и вставляет его в активное окно.

## Возможности

- ручная запись с помощью глобальной горячей клавиши;
- локальное распознавание речи без отправки аудио на сторонний сервер;
- замены, голосовые команды и макросы;
- проверка орфографии через LanguageTool;
- системный трей и визуальный индикатор записи;
- статистика транскрибаций;
- сборка автономного `.exe` через PyInstaller.

## Требования

- Windows 10/11;
- Python 3.10 или новее;
- микрофон;
- интернет для первоначального скачивания модели Whisper и компонентов LanguageTool.

## Установка для разработки

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Основная конфигурация находится в `settings.yaml`. Конфигурацию можно редактировать без изменения исходного кода.

## Тесты

```powershell
python -m pytest -q
```

## Сборка

```powershell
pyinstaller build.spec
```

Готовые файлы сборки появятся в `dist/`.

## Архитектура

Проект разделён на слои Domain, Application, Infrastructure и Core. Подробное описание — в [ARCHITECTURE.md](ARCHITECTURE.md).

## Публикация репозитория

Локальный Git-репозиторий уже подготовлен. После авторизации GitHub CLI публичный репозиторий можно создать и добавить remote без отправки коммита:

```powershell
gh auth login
gh repo create speech-to-text-v1 --public --source . --remote origin
```

Команда не публикует коммиты сама по себе.

## Лицензия

Проект распространяется по лицензии MIT. См. [LICENSE](LICENSE).
