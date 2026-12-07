"""Тесты AppService."""
import pytest
import numpy as np
from application.services.app_service import AppService
from domain.entities.transcription import TranscriptionResult
from domain.value_objects.language import Language


class TestAppService:
    def test_process_audio_success(
        self, mock_config, mock_transcriber, mock_spell_checker,
        mock_injector, mock_metrics, mock_sound, mock_visual, sample_audio
    ):
        service = AppService(
            config=mock_config,
            transcriber=mock_transcriber,
            spell_checker=mock_spell_checker,
            injector=mock_injector,
            metrics=mock_metrics,
            sound_notifier=mock_sound,
            visual_notifier=mock_visual,
        )
        
        service.process_audio(sample_audio, "silence")
        
        mock_transcriber.transcribe.assert_called_once()
        mock_injector.inject.assert_called_once()
        mock_metrics.record_transcription.assert_called_once()
        mock_sound.recording_started.assert_called_once()
        mock_sound.recording_stopped.assert_called_once()
    
    def test_process_audio_empty_result(
        self, mock_config, mock_transcriber, mock_spell_checker,
        mock_injector, mock_metrics, mock_sound, mock_visual, sample_audio
    ):
        mock_transcriber.transcribe.return_value = TranscriptionResult(
            text="",
            language=Language.russian(),
            confidence=0.0,
        )
        
        service = AppService(
            config=mock_config,
            transcriber=mock_transcriber,
            spell_checker=mock_spell_checker,
            injector=mock_injector,
            metrics=mock_metrics,
            sound_notifier=mock_sound,
            visual_notifier=mock_visual,
        )
        
        service.process_audio(sample_audio, "silence")
        
        mock_injector.inject.assert_not_called()
    
    def test_is_recording_flag(
        self, mock_config, mock_transcriber, mock_spell_checker,
        mock_injector, mock_metrics, mock_sound, mock_visual, sample_audio
    ):
        service = AppService(
            config=mock_config,
            transcriber=mock_transcriber,
            spell_checker=mock_spell_checker,
            injector=mock_injector,
            metrics=mock_metrics,
            sound_notifier=mock_sound,
            visual_notifier=mock_visual,
        )
        
        assert service.is_recording is False
        
        service.process_audio(sample_audio, "silence")
        
        assert service.is_recording is False  # После завершения