@echo off
rem Double-click to install or update dot-whale. No administrator rights needed.
set "DOTWHALE_SOURCE=%~dp0."
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference = 'Stop'; try { Invoke-Expression ([IO.File]::ReadAllText((Join-Path $env:DOTWHALE_SOURCE 'install.ps1'))) } catch { Write-Host $_ -ForegroundColor Red; exit 1 }"
set "RESULT=%ERRORLEVEL%"
if not defined CI pause
exit /b %RESULT%
