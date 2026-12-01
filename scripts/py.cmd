@echo off
rem Run project .venv python in UTF-8 mode (cmd/PowerShell). e.g. scripts\py.cmd -m pytest
setlocal
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
"%~dp0..\.venv\Scripts\python.exe" %*
exit /b %ERRORLEVEL%
