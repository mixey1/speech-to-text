# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files  # ← ДОБАВЬ ЭТУ СТРОКУ
block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('settings.yaml', '.'),
        ('plugins', 'plugins'),
    ] + collect_data_files('faster_whisper'),  # ← ДОБАВЬ ЭТУ СТРОКУ (упакует .onnx модель)
    hiddenimports=[
        'faster_whisper',
        'faster_whisper.transcribe',
        'faster_whisper.feature_extractor',
        'faster_whisper.audio',
        'torchaudio._torchaudio',
        'faster_whisper.tokenizer',
        'faster_whisper.utils',
        'faster_whisper.vad',
        'torch',
        'torch._C',
        'torchaudio',
        'torchaudio.functional',
        'torchaudio.transforms',
        'sounddevice',
        'pyperclip',
        'keyboard',
        'pynput',
        'pynput.keyboard',
        'pynput.mouse',
        'language_tool_python',
        'plyer',
        'plyer.platforms.win.notification',
        'yaml',
        'numpy',
        'scipy',
        'scipy.special',
        'ctranslate2',
        'PyQt6',
        'PyQt6.QtWidgets',
        'PyQt6.QtCore',
        'PyQt6.QtGui',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='VoiceToChat',
    icon='icon.ico',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # ← True для отладки, False для релиза
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)