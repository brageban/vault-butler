@echo off
rem Push-to-talk for the vault agent: hold F9, speak, release. See bin/ptt.py.
set VENV=%LOCALAPPDATA%\vault-voice\ptt-venv
if not exist "%VENV%\Scripts\python.exe" (
  python -m venv "%VENV%" && "%VENV%\Scripts\python" -m pip install -q -r "%~dp0ptt-requirements.txt"
)
"%VENV%\Scripts\python" -I "%~dp0ptt.py" %*
