#!/bin/bash
# Frostline Angler omgång 2 (18 dec 2026, Carls «Gör om ljudeffekterna»): bara effekterna, 24 ljud × 3 tagningar
# med Stable Audio. Musiken och miljöslingorna rörs inte. Startas via fa2_start.cmd (jobb.mjs kor väntar på turen).
# Efteråt: analys + spektrogram i ut-fa2/sfx (FA_UT), utan att något kodas in i spelet. Valet görs av sessionen.
set -u
cd /d/GamesProjects/ai-ljud
export SANTA_LAS_I_SKRIPTET=1 PYTHONIOENCODING=utf-8
PY=venv/Scripts/python.exe
PYACE=venv-ace/Scripts/python.exe
export FA_KO_NR=${FA_KO_NR:-${JOBB_KO_NR:-}}
mkdir -p ut-fa2
echo "$(date +%H:%M:%S) start omgång 2 (kö ${FA_KO_NR:-?}, jobb ${JOBB_ID:-?})"
OK=""
for FORSOK in 1 2 3; do   # färdiga tagningar hoppas över, så ett dödat försök fortsätter där det slutade
  echo "$(date +%H:%M:%S) försök $FORSOK"
  $PY santa_kor.py $PY gen_fa2_sfx.py ${FA2_ARGS:-} >> ut-fa2-sfx.log 2>&1 && { OK=1; break; }
  sleep 10
done
[ -n "$OK" ] || echo "LJUD MISSLYCKADES, se ut-fa2-sfx.log"
FA_UT=ut-fa2 FA_SPEL=ut-fa2/spel $PYACE fa_valj.py analys > ut-fa2-analys.log 2>&1 || echo "ANALYS MISSLYCKADES"
tail -3 ut-fa2-analys.log
echo "$(date +%H:%M:%S) KLART omgång 2 (ok=${OK:-nej})"
exit 0
