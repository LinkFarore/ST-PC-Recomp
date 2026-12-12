@echo off
rem Double-click to build the PC port from your own Spirit Tracks (USA) ROM, Rev 0 or Rev 1.
rem (Runs BUILD-WINDOWS.ps1; PowerShell's script policy is bypassed for this one script only.)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0BUILD-WINDOWS.ps1" %*
