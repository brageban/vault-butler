@echo off
rem Start the vault assistant with Remote Control on, so it can be used from the Claude app.
rem Usage: assistant            (new session)
rem        assistant -c         (continue the last session)
cd /d "%~dp0.."
claude --remote-control assistant %*
