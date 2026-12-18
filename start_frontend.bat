@echo off
setlocal
cd /d "%~dp0"
set "PATH=D:\app\NodeJS;D:\app\Git\cmd;D:\app\FFmpeg\ffmpeg-9.1-essentials_build\bin;%PATH%"
if not defined COREPACK_HOME if exist "D:\app\Caches\corepack" set "COREPACK_HOME=D:\app\Caches\corepack"
call corepack.cmd pnpm@10.12.4 run dev --port 5173 --strictPort
exit /b %errorlevel%
