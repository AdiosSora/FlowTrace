@echo off
setlocal
cd /d "%~dp0"
echo === FlowTrace v0.77 environment check ===
echo OS: %OS% / Architecture: %PROCESSOR_ARCHITECTURE%
where dotnet >nul 2>&1
if errorlevel 1 (
  echo [MISSING] .NET 10 SDK x64: https://dotnet.microsoft.com/download/dotnet/10.0
) else (
  dotnet --list-sdks
  dotnet --list-sdks | findstr /b "10\." >nul
  if errorlevel 1 (echo [CHECK] .NET 10 SDK not found.) else (echo [OK] .NET 10 SDK found.)
)
echo === WebView2 runtime registration (indicative) ===
reg query "HKLM\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients" /s /f "Microsoft Edge WebView2 Runtime" /d 2>nul
reg query "HKCU\SOFTWARE\Microsoft\EdgeUpdate\Clients" /s /f "Microsoft Edge WebView2 Runtime" /d 2>nul
echo If not found, check installed apps or install from https://developer.microsoft.com/microsoft-edge/webview2/
echo No Oracle, PostgreSQL, SQLite server, or Office installation is needed to build.
echo The first build requires NuGet access. Follow your organization's security policy.
pause
