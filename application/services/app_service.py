"""Application Service: оркестрация бизнес-логики."""
import logging
import threading
from typing import Optional
import numpy as np

from domain.entities.transcription import TranscriptionResult
from domain.value_objects.language import Language
from domain.ports.transcriber_port import TranscriberPort
from domain.ports.spell_checker_port import SpellCheckerPort
from domain.ports.text_injector_port import TextInjectorPort
from domain.ports.config_port import ConfigPort
from domain.ports.metrics_port import MetricsPort
from domain.ports.notification_port import SoundNotificationPort, VisualNotificationPort
from domain.events.events import (
    RecordingStarted, RecordingStopped, 
    TranscriptionCompleted, TextInjected, ErrorOccurred
)

from application.use_cases.transcribe import TranscribeUseCase
from application.use_cases.process_text import ProcessTextUseCase
from application.use_cases.inject_text import InjectTextUseCase

logger = logging.getLogger(__name__)


class AppService:
    """Оркестрирует use cases и управляет потоком данных."""
    
    def __init__(
        self,
        config: ConfigPort,
        transcriber: TranscriberPort,
        spell_checker: Optional[SpellCheckerPort],
        injector: TextInjectorPort,
        metrics: MetricsPort,
        sound_notifier: SoundNotificationPort,
        visual_notifier: VisualNotificationPort,
    ):
        self._config = config
        self._transcriber = transcriber
        self._spell_checker = spell_checker
        self._injector = injector
        self._metrics = metrics
        self._sound = sound_notifier
        self._visual = visual_notifier
        
        # Use Cases
        self._transcribe_uc = TranscribeUseCase(transcriber)
        self._process_uc = ProcessTextUseCase(
            spell_checker=spell_checker,
            replacements=config.get("replacements", []),
            commands=config.get("commands", {}),
            macros=config.get("macros", {}),
            bot_commands=config.get("bot_commands", {}),
            spellcheck_enabled=config.get("behavior.spellcheck_enabled", True),
        )
        self._inject_uc = InjectTextUseCase(injector)
        
        self._is_recording = False
        self._lock = threading.Lock()
    
    @property
    def is_recording(self) -> bool:
        return self._is_recording
    
    def process_audio(
        self, 
        audio: np.ndarray, 
        mode_name: str,
        language: Optional[Language] = None
    ) -> None:
        """Полный цикл с ПОДРОБНЫМ логированием."""
        with self._lock:
            if self._is_recording:
                logger.warning("⏳ AppService уже обрабатывает аудио...")
                return
            self._is_recording = True
        
        try:
            logger.info(f"🎙 [AppService 1/5] Начало обработки (режим: {mode_name})")
            self._sound.recording_started()
            
            # 1. Транскрибация
            logger.info(f"🔄 [AppService 2/5] Вызываю Whisper...")
            result = self._transcribe_uc.execute(audio, language)
            logger.info(f"📊 [AppService 2/5] Whisper вернул: text='{result.text[:50]}', lang={result.language}, conf={result.confidence:.2f}, dur={result.duration_sec:.2f}с")
            
            if result.is_empty:
                logger.warning("❌ [AppService 2/5] Пустой результат транскрибации")
                return
            
            logger.info(f"📝 [AppService 2/5] Распознано: '{result.text}'")
            
            # 2. Обработка текста
            logger.info(f"🔄 [AppService 3/5] Обрабатываю текст...")
            context = self._process_uc.execute(result.text)
            logger.info(f"📋 [AppService 3/5] Контекст: handled_as={context.get('handled_as')}, errors={context.get('errors_found', 0)}")
            
            if context.get("handled_as") in ("macro", "bot_command", "command"):
                logger.info(f"⚡ [AppService 3/5] Обработано как: {context['handled_as']}")
                if context.get("result"):
                    logger.info(f"📤 [AppService 3/5] Вставляю результат команды: '{context['result'][:50]}'")
                    self._inject_uc.execute(context["result"])
                return
            
            # 3. Вставка текста
            if context.get("result"):
                import threading
                logger.info(f"📤 [AppService 4/5] Вставляю текст (thread={threading.current_thread().name}): '{context['result'][:80]}'")
                self._inject_uc.execute(context["result"])
                logger.info(f"✅ [AppService 4/5] Текст вставлен")
            else:
                logger.warning(f"⚠️ [AppService 4/5] Текст не вставляется (result=None)")
            
            # 4. Метрики
            logger.info(f"📊 [AppService 5/5] Записываю метрики...")
            self._metrics.record_transcription(
                raw_text=result.text,
                corrected_text=context.get("result") or "",
                duration_sec=result.duration_sec,
                mode=mode_name,
                errors_count=context.get("errors_found", 0),
            )
            
            logger.info(f"✅ [AppService 5/5] Готово! Время: {result.duration_sec:.2f} сек")
            
        except Exception as e:
            logger.error(f"❌ КРИТИЧЕСКАЯ ОШИБКА в AppService: {e}", exc_info=True)
            self._sound.error()
        finally:
            with self._lock:
                self._is_recording = False
            self._sound.recording_stopped()
            logger.info("⏹ [AppService] Обработка завершена")