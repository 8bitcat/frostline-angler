# Frostline Angler – överlämning (2026-12-18, ljudeffekterna omgång 2)

18 dec: 1.1 är godkänd (READY_FOR_SALE). v1.1 är mergad till master (7be9a0c), och **master är nu enda grenen**.
Självuppdateringarna skrivs till `version-1.1.json`. `version.json` står kvar på 1.0.5 för 1.0-apparna, och
`app/paket.mjs` tar aldrig bort paketen som de två filerna pekar på.

- **1.1.1** (6c50538) «Ljudet spelas nu på iPhone»: dagens ljud till 1.1-appen, eftersom bygge 3 inte hade något.
- **1.1.2** (47bcc65) «Nya ljudeffekter»: alla effekter omgjorda med Stable Audio (3–6 tagningar, bästa vald med CLAP),
  med jämna nivåer. Där ingår också apprapportens u1, u2, m5, m6 och p2 (sessionen lovely-seal). Detaljerna står i
  BESLUT.md «Ljudeffekterna omgång 2», och skripten ligger i `tools/ljud/`.
- **Apprapportens förslag** (Carl: «genomför allt») byggs av sessionen som gjorde rapporten, i Carls ordning.
- **Släpp när någon annan har osparade ändringar i mappen:** släpp från en egen worktree på master-commiten
  (`git worktree add -b rel/x ../frostline-rel master`, junction till node_modules, sedan slapp med
  `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=push.default GIT_CONFIG_VALUE_0=upstream` och `-u origin/master`), eftersom
  slapp bygger paketet ur arbetskatalogen och kör `git add -A`. Ta bort junctionerna med `rmdir` före
  `git worktree remove`.
- `capacitor.config.json` och `public/` ligger i `stash@{0}` («WIP v1.1 — capacitor-kopior»). Committa dem aldrig.
- Kvar från listan nedan: NY_VARLD, eventet «Fjorden öppnar» (p4 i rapporten), PPO-testet (p5) och de 27
  Game Center-prestationerna i nästa App Store-version.

## Läget

| Vad | Läge |
|---|---|
| 1.0 | READY_FOR_SALE sedan 14 dec (inskick 27396c54) |
| OTA 1.0.1 (master, version.json) | Ute 15 dec (c895c09): 15 språk och tydligare napp |
| OTA 1.0.2 (master, version.json) | Ute 15 dec 08:2x (f691522): AI-ljudet (25 effekter, meny- och sjömusik) |
| OTA 1.0.3 (master, version.json) | Ute 16 dec (9f8170a + 7f18b56, tagg v1.0.3): «Ljudet spelas nu på iPhone». Capacitor svarar ljudfiler med status 0, och sound.js kastade bort dem. Pages serverar 1.0.3, sha256 91a10c83… stämmer |
| OTA 1.0.4 (master, version.json) | Ute 16 dec 16:3x (a5c9922, tagg v1.0.4): «Nya ljud», ny `sprattel` av en riktig CC0-fiskinspelning. Pages serverar 1.0.4, sha256 8de350aa… stämmer |
| OTA 1.0.5 (master, version.json) | Ute 16 dec 23:xx (615d20b, tagg v1.0.5): «Miljöljud», de fyra godkända slingorna. Pages serverar 1.0.5, sha256 34e7e7de… stämmer |
| 1.1 bygge 3 | READY_FOR_SALE (inskick e54de01d), godkänd till 18 dec |
| OTA 1.1.1 (master, version-1.1.json) | Ute 18 dec (6c50538): ljudet i 1.1-appen. sha256 e3fd2659… stämmer |
| OTA 1.1.2 (master, version-1.1.json) | Ute 18 dec (47bcc65): nya ljudeffekter, jämna nivåer + rapporten u1/u2/m5/m6/p2. sha256 603e1c16… stämmer |

Med i 1.1:
- Drömgården-grafiken och den nya ikonen.
- Ishavsfjorden (E1–E6).
- «Dela + Fler spel» (flerspel8.js, @capacitor/share).
- Köpen fjordkort, fjordpaket och garderob.
- Game Center: tre topplistor och 16 av 43 prestationer.

Allt står i BESLUT.md.

## Det som körs i bakgrunden (överlever att fönstret stängs)

Båda jobben är startade fristående med `Invoke-CimMethod Win32_Process Create`, så de är inte knutna till någon
Claude-session. De kan startas om, eftersom de hoppar över det som redan är klart.

### 1. Game Center: de 27 andra prestationerna (språk och bilder) – KLART 15 dec 06:43

Alla 43 prestationer har språk och färdiga bilder på 15 språk. Loggen visar två körningar som båda slutade med «klart, kod 0», utan ✗. De 27 nya väntar på nästa appversion. Det som följer gäller bara om något behöver göras om.

- Logg: `D:\GamesProjects\frostline-angler\gc-uppladdning.log`. Raden `klart, kod 0` betyder att uppladdningen är klar.
- Takt: högst ett anrop var 3:e sekund. Verktyget väntar 60 s vid 429 och följer `_lock\asc-paus.json`.
- Kolla läget: `node app/tools/asc-gamecenter.mjs koll` («UTAN BILD» = inte klart).
- Starta om, om processen har dött:
  ```
  powershell -NoProfile -Command "Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine='cmd.exe /c D:\GamesProjects\frostline-angler\tools\gc-start.cmd'}"
  ```
- Kontrollera att den lever:
  ```
  powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | ? CommandLine -match 'asc-gamecenter'"
  ```

### 2. AI-ljudet (gpu:33, job-000049) – KLART 15 dec 08:09, ute som OTA 1.0.2

- Jobbet blev klart 08:09 och gav 25 effekter plus musiken `meny` och `sjo`.
- `natt` saknas. ACE-Step gick över minnestaket på 6 GB i alla fyra försöken. `js/sound.js` spelar därför sjöspåret
  under norrskenet.
- Släpptes från master som **1.0.2** (b1797dc + f691522). Pages serverar version.json 1.0.2, och zip-filens sha256 är
  37410c14….
- Prov: npm test «inga fel», och 27 filer laddas i webbläsaren.
- Samma commit ligger i v1.1 (b9a469d).
- **Bygge 3 av 1.1 har inget ljud.** Släpp därför `node tools/slapp.mjs 1.1.1 "Ljudet spelas nu på iPhone"` direkt efter godkännandet
  och mergen (steg 1 under «Efter att 1.1 är godkänd»). Annars tystnar spelet för den som går från 1.0.2 till 1.1.
- Nattspåret görs senare med samma kedja. Färdiga filer hoppas över. Se `audio/README.md`.

Det som följer är kvar som referens:

- 3 låtar × 2 (ACE-Step) och 25 ljud × 3 (Stable Audio).
- Logg: `D:\GamesProjects\ai-ljud\ut-fa-kedja.log`.
- Kontrollera att den lever:
  ```
  powershell -NoProfile -Command "Get-CimInstance Win32_Process | ? CommandLine -match 'fa_kedja'"
  ```
- Starta om, om processen har dött:
  ```
  powershell -NoProfile -Command "Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine='cmd.exe /c D:\GamesProjects\ai-ljud\fa_start.cmd job-000049'}"
  ```
  Om raden är borta ur kön: lägg ett nytt jobb med
  `node D:/GamesProjects/kontrolltorn/app/jobb/jobb.mjs ny --ko gpu --session "<namn>" --jobb "Frostline-ljud: fa_kedja.sh" --tid "~55 min"`.
- När kedjan är klar har `fa_valj.py auto` kodat ljuden till `audio/sfx` och `audio/music`. Kontrollera dem med
  `ai-ljud\venv-ace\Scripts\python ai-ljud\fa_valj.py kontroll`.
- Ljudet släpps som självuppdatering:
  - **Om 1.1 är godkänd och v1.1 är mergad till master:** `node tools/slapp.mjs 1.1.1 "Ljudet spelas nu på iPhone"`. Skriptet skriver
    version-1.1.json. Ljudet når då bara 1.1-apparna.
  - **Om 1.1 inte är godkänd än:** släpp det från master som 1.0.2, så att 1.0-apparna får det via version.json.
    Släpp sedan samma ljud i 1.1-linjen efter godkännandet.
  - Före slapp: stasha `app/ios/App/App/capacitor.config.json` och `app/ios/App/App/public/`, eftersom slapp kör
    `git add -A`.

## Efter att 1.1 är godkänd (PLAN-1.1.md, steg 4–6)

1. Merga v1.1 till master. Därefter skriver `tools/slapp.mjs` till `version-1.1.json`, och `version.json` rörs inte mer.
   - `js/config.js` krockar troligen (master 1.0.2, v1.1 1.1.0). Behåll 1.1.0.
   - Kör sedan `node tools/slapp.mjs 1.1.1 "Ljudet spelas nu på iPhone"` direkt, så att 1.1-apparna får ljudet. 1.1.1 tar också med
     rättningen på sjökortet (zonnamnet krockade med «8/8 arter» på svenska, js/map.js).
   - Det finns en fälla. version.json (1.0-apparna) pekar på `app-paket/frostline-1.0.3.zip`, men `app/paket.mjs`
     sparar bara de två senaste zip-filerna. Den zip-filen ska därför ligga kvar, eller version.json ska pekas om,
     från och med 1.1.2.
   - **version.json krockar i mergen** (v1.1 har 1.0.1, master 1.0.3). Behåll masters 1.0.3, annars får 1.0-apparna
     tillbaka det tysta ljudet. Ljudrättningen (status 0, js/sound.js) finns redan i v1.1 (2bc346a), så 1.1.1 och
     nästa App Store-bygge har den. Provet `node tools/ljud-status0.mjs` ingår nu i `npm test`.
2. Sätt `NY_VARLD` i `server/wrangler.toml` till släppdagen och kör `bash tools/server-deploy.sh`. Det skickar
   «Ny värld öppen!» till spelare som slutat.
3. In-App Event «Fjorden öppnar»: utkastet finns redan (6847643021, DRAFT, kort och sida på 15 språk, preliminär
   start 18 dec). Sätt rätt startdag och skicka in:
   ```
   node app/tools/asc-event.mjs skapa fjorden --start <släppdag>T08:00:00Z
   node app/tools/asc-event.mjs skicka fjorden
   ```
4. Testet av produktsidan (PPO): experimentet «Skarmbilder: fjorden eller norrskenet (dec 2026)» finns som utkast
   (db5c8e63, varianterna fjord och natt, en-US och sv). När 1.1 är READY_FOR_SALE och eventet är inskickat och klart
   (bara ett inskick åt gången):
   ```
   node app/tools/asc-ppo.mjs skicka 1.1
   node app/tools/asc-ppo.mjs starta 1.1     # när Apple har godkänt experimentet
   ```
   **Variantbilderna laddas upp fristående** (tools/ppo-start.cmd, startad 15 dec eftermiddag, eftersom ASC-nyckeln
   gav 429). Loggen ligger i `ppo-uppladdning.log`, och raden `klart, kod 0` betyder att den är klar. Kontrollera
   sedan med `asc-ppo.mjs bilder`: varje rad ska säga «redan uppladdade», som nu jämför md5 och inte filnamn. Apple
   kopierar originalets bilder till varianterna med samma filnamn.
   Låt testet gå minst 14 dagar och skicka inte in en ny App Store-version under tiden (självuppdateringar går bra),
   eftersom en ny version avbryter testet. Bilderna görs om med `node tools/tur.mjs --butik --ppo fjord|natt --lang sv|en`.

## Med i nästa version (1.1.1 eller 1.2, ett nytt App Store-bygge)

- **De 27 Game Center-prestationerna:**
  - Kolla att `asc-gamecenter.mjs koll` inte visar någon «UTAN BILD».
  - Skapa versionen: `asc-app.mjs nyversion --version <x>`.
  - Lägg prestationerna i inskicket: `asc-gamecenter.mjs inskick --version <x>`. Den tar bara med prestationer som
    har bild på alla språk.
  - Skicka in: `asc-app.mjs skicka`.
- **Egna skärmbilder för de 13 språken** (de, fr, es, it, pt, nl, nb, da, fi, pl, tr, id, cs). I dag visar de de
  engelska.
  - Ta bilderna med `node tools/storebilder.mjs <id>`. Kontrollera först att verktyget tar emot språket: `tur.mjs --butik`
    gör bara sv och en i dag. Bilderna hamnar i `app/store/skarmbilder/<id>/`.
  - Ladda upp med `node app/tools/asc-app.mjs bilder`.
- **AI-ljudet:** 1.0.2 är ute. Det som är kvar är 1.1.1 efter godkännandet och nattspåret, båda som
  självuppdatering.

## Att tänka på

- **ASC-nyckeln** har 3 600 anrop i timmen, och alla sessioner delar den. Kör aldrig ASC-verktyg parallellt.
  Respektera `_lock\asc-paus.json`.
- **Bygge:** `MSYS_NO_PATHCONV=1 node ../kontrolltorn/app/jobb/jobb.mjs kor bygg:<nr> -- wsl.exe -d Ubuntu -- bash /mnt/d/GamesProjects/frostline-angler/ios-linux/bygg.sh frostline <version>`.
  Kör `jobb.mjs ny --ko bygg …` först.
- **Push** med 8bitcat-token: `GH_TOKEN="$(gh auth token --user 8bitcat)"` och credential-helper. Byt inte aktivt
  gh-konto.
- **Committa aldrig** `app/ios/App/App/capacitor.config.json` eller `app/ios/App/App/public/`.

## Miljöslingorna (2026-12-16 kväll) – UTE i 1.0.5

- Carl tryckte «Ja, lägg in» 22:21 för `frusen-sjo-1`, `isvind_sjo`, `is_knakar` och `fjall_kvall`. De ligger i
  `audio/miljo/` (−26 LUFS), och `MILJO_PA = true`. `frusen-sjo-2` var inte med och ligger inte i spelet.
- Plats och tid väljer slinga (`miljoVal` i js/sound.js): skymning `fjall_kvall`, dag på Norrsjön/Djupsjön `isvind_sjo`
  som växlar med `frusen-sjo-1`, annars `frusen-sjo-1`. `is_knakar` ligger svagt under på isen. Nivåer och mätning
  står i BESLUT.md.
- Släppt från master som 1.0.5, eftersom 1.1 inte är godkänd. v1.1 har samma ändring, så 1.1.1 tar med den.
- Ska fler slingor in (kust, isvak) räcker det att lägga filen i `audio/miljo/`, lägga till den i `MILJO_FILER` och
  välja den i `miljoVal`.

## Ljudvalen från ljudsidan (2026-12-16 eftermiddag)

- **sprattel:** omgjord av en riktig inspelning (freesound 563593, CC0) och ute i 1.0.4. Ändringen finns också i
  v1.1 (b886fb2), så 1.1.1 tar med den.
- **Miljöljud i stället för meny- och sjömusiken:** *(inaktuellt, ute i 1.0.5, se ovan)* `frusen-sjo-1` och `frusen-sjo-2` i `D:\GamesProjects\miljoljud\inspelat`
  väntade på Carls OK. Koden är klar men avstängd (`MILJO_PA = false` i `js/sound.js`), och musiken spelas som förut.
  - **När OK kommer:** kopiera de godkända slingorna till `audio/miljo/` och rätta `MILJO.slingor`. Sätt `MILJO_PA = true`,
    kör `npm test` och släpp «Nya ljud» (på master som 1.0.x före mergen, eller som 1.1.x efter den).
  - Nivån: gain 0,25 och ducking 0,4 under effekterna. Mätningen står i BESLUT.md och görs med
    `python tools/miljo_mix.py <slinga> 0.25 --duck 0.4`.
- Carl önskade «flera slingor för livet ute på en isvak/kusten». Biblioteket har två för frusen sjö. Fler (till exempel
  kust och isvak med vatten som skvalpar mot iskanten och måsar långt bort) kan byggas med
  `miljoljud/tools/inspelat_ute.py` om Carl vill ha dem.
