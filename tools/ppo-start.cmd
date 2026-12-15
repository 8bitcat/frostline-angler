@echo off
rem PPO-bilderna fristående (överlever att sessionen stängs); väntar ut 429 och tornets ASC-paus
cd /d D:\GamesProjects\frostline-angler
echo %date% %time% start >> ppo-uppladdning.log
node app\tools\asc-ppo.mjs bilder >> ppo-uppladdning.log 2>&1
node app\tools\asc-ppo.mjs lage >> ppo-uppladdning.log 2>&1
echo %date% %time% klart, kod %errorlevel% >> ppo-uppladdning.log
