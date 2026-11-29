@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" >nul 2>&1
if errorlevel 1 goto root_error
set "PROJECT=%CD%\src\TestEvidenceStudio\TestEvidenceStudio.csproj"
set "OUTPUT=%CD%\dist\win-x64"
echo Build root: "%CD%"
echo Project: "%PROJECT%"
if not exist "%PROJECT%" goto project_missing
where dotnet >nul 2>&1
if errorlevel 1 goto sdk_missing
dotnet publish "%PROJECT%" -c Release -r win-x64 --self-contained true -o "%OUTPUT%"
set "BUILD_RC=%ERRORLEVEL%"
if not "%BUILD_RC%"=="0" goto build_failed
if not exist "%OUTPUT%\FlowTrace.exe" goto output_missing
echo Build succeeded: "%OUTPUT%\FlowTrace.exe"
set "BUILD_RC=0"
goto finish

:project_missing
echo [ERROR] Project file not found.
echo Extract ALL files from the ZIP to a local folder before running build.cmd.
echo Keep build.cmd and the src folder in the same directory.
echo Expected: "%PROJECT%"
set "BUILD_RC=2"
goto finish

:sdk_missing
echo [ERROR] .NET 10 SDK is required.
echo https://dotnet.microsoft.com/download/dotnet/10.0
set "BUILD_RC=3"
goto finish

:build_failed
echo [ERROR] dotnet publish failed. Exit code: %BUILD_RC%
echo Check SDK, NuGet connectivity and the errors above.
goto finish

:output_missing
echo [ERROR] Publish completed but the expected EXE was not found.
echo Expected: "%OUTPUT%\FlowTrace.exe"
set "BUILD_RC=4"
goto finish

:root_error
echo [ERROR] Cannot access the folder containing build.cmd.
echo Extract ALL files from the ZIP to a local folder first.
pause
exit /b 5

:finish
popd
pause
exit /b %BUILD_RC%
