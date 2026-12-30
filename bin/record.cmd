@echo off
rem Meeting recorder toggle: start if idle, stop and transcribe if recording. See bin/record.py.
"%LOCALAPPDATA%\vault-voice\ptt-venv\Scripts\python.exe" -I "%~dp0record.py" toggle
