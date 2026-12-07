"""Тесты автозапуска."""
import pytest
from unittest.mock import MagicMock, patch
from infrastructure.persistence.autostart import WindowsAutostart


class TestWindowsAutostart:
    @patch("infrastructure.persistence.autostart.sys")
    def test_is_enabled_returns_false_if_not_windows(self, mock_sys):
        mock_sys.platform = "linux"
        autostart = WindowsAutostart()
        assert autostart.is_enabled() is False
    
    @patch("infrastructure.persistence.autostart.sys")
    @patch("infrastructure.persistence.autostart.winreg")
    def test_is_enabled_returns_true_if_key_exists(self, mock_winreg, mock_sys):
        mock_sys.platform = "win32"
        mock_winreg.HKEY_CURRENT_USER = 1
        mock_winreg.KEY_READ = 2
        
        mock_key = MagicMock()
        mock_winreg.OpenKey.return_value = mock_key
        mock_winreg.QueryValueEx.return_value = ("path", 1)
        
        autostart = WindowsAutostart()
        assert autostart.is_enabled() is True
    
    @patch("infrastructure.persistence.autostart.sys")
    @patch("infrastructure.persistence.autostart.winreg")
    def test_enable_creates_registry_key(self, mock_winreg, mock_sys):
        mock_sys.platform = "win32"
        mock_sys.frozen = False
        mock_sys.executable = "python.exe"
        mock_winreg.HKEY_CURRENT_USER = 1
        mock_winreg.KEY_SET_VALUE = 4
        mock_winreg.REG_SZ = 1
        
        mock_key = MagicMock()
        mock_winreg.OpenKey.return_value = mock_key
        
        autostart = WindowsAutostart()
        result = autostart.enable()
        
        assert result is True
        mock_winreg.SetValueEx.assert_called_once()
    
    @patch("infrastructure.persistence.autostart.sys")
    @patch("infrastructure.persistence.autostart.winreg")
    def test_disable_removes_key(self, mock_winreg, mock_sys):
        mock_sys.platform = "win32"
        mock_winreg.HKEY_CURRENT_USER = 1
        mock_winreg.KEY_SET_VALUE = 4
        
        mock_key = MagicMock()
        mock_winreg.OpenKey.return_value = mock_key
        
        autostart = WindowsAutostart()
        result = autostart.disable()
        
        assert result is True
        mock_winreg.DeleteValue.assert_called_once()