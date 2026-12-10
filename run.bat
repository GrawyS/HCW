@echo off
setlocal
set PYTHONPATH=%~dp0src
python -m cfgtool %*
exit /b %errorlevel%
