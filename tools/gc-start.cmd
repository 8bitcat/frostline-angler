@echo off
rem Frostline Angler: laddar upp Game Center (topplistor, prestationer, bilder) fristående, så att det överlever att
rem Claude-sessionen slutar. Verktyget kan köras om, eftersom det hoppar över det som redan finns. Det skickar högst ett
rem anrop var 3:e sekund och följer _lock\asc-paus.json.
rem Startas dolt med:  powershell -NoProfile -Command "Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine='cmd.exe /c D:\GamesProjects\frostline-angler\tools\gc-start.cmd'}"
rem Logg: D:\GamesProjects\frostline-angler\gc-uppladdning.log (ignoreras av git)
cd /d D:\GamesProjects\frostline-angler
echo %date% %time% gc-start.cmd >> gc-uppladdning.log
"C:\Program Files\nodejs\node.exe" app\tools\asc-gamecenter.mjs allt >> gc-uppladdning.log 2>&1
echo %date% %time% klart, kod %errorlevel% >> gc-uppladdning.log
