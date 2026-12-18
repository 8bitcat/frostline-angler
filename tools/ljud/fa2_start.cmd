@echo off
rem Frostline Angler omgång 2: startar effektkedjan fristående (överlever att Claude-sessionen slutar).
rem   fa2_start.cmd gpu:<nr>
cd /d D:\GamesProjects\ai-ljud
if not "%2"=="" set FA2_ARGS=%2 %3
set PYTHONIOENCODING=utf-8
echo %date% %time% fa2_start.cmd %1 >> ut-fa2-kedja.log
"C:\Program Files\nodejs\node.exe" D:\GamesProjects\kontrolltorn\app\jobb\jobb.mjs kor %1 --utan-heavy --agare "Frostline Angler" -- "C:\Program Files\Git\bin\bash.exe" /d/GamesProjects/ai-ljud/fa2_kedja.sh >> ut-fa2-kedja.log 2>&1
echo %date% %time% fa2_start.cmd slut, kod %errorlevel% >> ut-fa2-kedja.log
