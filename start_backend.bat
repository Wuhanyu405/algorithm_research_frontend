@echo off
setlocal
cd /d "%~dp0"
set "PATH=D:\app\NodeJS;D:\app\Git\cmd;D:\app\FFmpeg\ffmpeg-9.1-essentials_build\bin;%PATH%"
if not defined A046_PYTHON set "A046_PYTHON=%~dp0..\..\A046_DiscreteWM.venv\Scripts\python.exe"
if not exist "%A046_PYTHON%" (echo Python environment missing & exit /b 1)
cd algorithms\group_a046_discretewm
"%A046_PYTHON%" service.py --host 127.0.0.1 --port 8000
exit /b %errorlevel%
