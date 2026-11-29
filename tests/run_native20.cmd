@echo off
setlocal
cd /d "%~dp0.."
dotnet run --project tests\native20\NativeStorageTests.csproj
exit /b %ERRORLEVEL%
