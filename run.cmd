@echo off
setlocal
cd /d "%~dp0"
if not exist "%~dp0dist\win-x64\FlowTrace.exe" (
  echo Run build.cmd first.
  pause
  exit /b 1
)
start "" "%~dp0dist\win-x64\FlowTrace.exe"
