# Praktiskt test av Agent Skill: commit-message

Dokumentation av ett praktiskt test av Agent Skill `commit-message` i LogSiren.
Testet genomfördes 2026-12-30 på en verklig, redan genomförd ändring i repot.
Inga filer i projektet ändrades, inga commits skapades och ingen branch eller PR
öppnades under själva testet.

| | |
|---|---|
| Skill | `skills/commit-message/SKILL.md` |
| Testat objekt | commit `22881f1f` (PR #13, gren `fix/file-errors-exit-code`) |
| Diffkälla | skrivskyddad jämförelse av filversioner, korsverifierad mot GitHub-API:et |
| Utfall | skillen gick att följa; en avvikelse hittades i det ursprungliga commit-meddelandet |

## 1. Skillens instruktioner lästes och följdes

`SKILL.md` innehåller fyra steg i arbetsflödet. Alla fyra lästes och följdes:

1. Kör `git diff --staged` och läs igenom ändringarna.
2. Föreslå `<typ>: <kort beskrivning på svenska>`, där typ är en av
   `feat`, `fix`, `docs`, `test`, `refactor`, `chore` (Conventional Commits).
3. Håll första raden under 72 tecken. Lägg bara till en förklarande text under
   om anledningen till ändringen inte är uppenbar.
4. Visa meddelandet och vänta på godkännande innan någon commit skapas.

Steg 1 kunde inte köras bokstavligt, eftersom inget var staged (se avsnitt 8).
Det löstes genom att läsa motsvarande diff skrivskyddat i stället. Steg 4
följdes genom att inget meddelande omsattes i en commit – testet stannade vid
förslag.

## 2. Testobjekt: en verklig historisk ändring

Repot är en shallow klon, så bara `cb2259c` fanns lokalt. Därför valdes en
avgränsad, verklig ändring ur historiken: commit `22881f1f`, som kom in via
PR #13 (`fix/file-errors-exit-code`) och slogs ihop i `322d1417`.

Ändringen är ett bra testobjekt eftersom den

- rör produktionskod, tester och dokumentation i samma commit,
- har ett tydligt syfte (robustare filhantering),
- redan hade ett commit-meddelande som gick att granska mot skillens regler.

## 3. Skrivskyddad diff och korsverifiering

Diffen togs fram utan att röra projektkatalogen:

1. Före- och efterversioner av `README.md`, `log_monitor.py` och
   `test_log_monitor.py` hämtades till `/tmp/cm-demo/before` respektive
   `/tmp/cm-demo/after` (före = `7bd0c5fb`, efter = `22881f1f`).
2. Versionerna jämfördes med `git diff --no-index before after`, vilket ger
   samma unified-format som `git diff --staged`.
3. Resultatet jämfördes rad för rad mot `files[].patch` från
   `GET /repos/Katajunabtahi/Log-Siren/commits/22881f1f`. Patcharna stämde.
4. Tempkatalogen togs bort efteråt. `git status` var tom både före och efter.

Diffstatistik:

```
 README.md           |  4 +++-
 log_monitor.py      | 23 +++++++++--------------
 test_log_monitor.py | 68 +++++++++++++++++++++++++++++++++++++++++++++++++---
 3 files changed, 77 insertions(+), 18 deletions(-)
```

En första ansats jämförde mot `322d1417`, men det är en merge-commit som redan
innehåller fixen, så diffen blev tom. Rätt jämförelsepunkt var `7bd0c5fb`,
alltså commiten före grenen.

## 4. Ändringens innehåll

| Fil | Ändring |
|---|---|
| `log_monitor.py` | `open(filepath, "r")` blev `open(filepath, "r", encoding="utf-8", errors="replace")`, så att ett enstaka tecken i annan kodning inte avbryter analysen |
| `log_monitor.py` | `main()` fångar nu `IsADirectoryError` och `OSError` vid läsning och avslutar med `EXIT_IO_ERROR` (exit-kod 6) och ett tydligt felmeddelande i stället för traceback |
| `log_monitor.py` | en dubblerad `write_report()`-definition togs bort |
| `test_log_monitor.py` | nya testklasser `TestReadLogLines` och `TestCliFileErrors` som täcker icke-UTF-8-data, mapp som loggfil och saknad output-mapp |
| `README.md` | förtydligar UTF-8-beteendet och att exit-kod 6 används vid filfel, samt förtydligad rad i exitkodstabellen |

Exit-koden verifierades i källkoden: `EXIT_IO_ERROR = 6` (rad 26 i
`log_monitor.py`), och exitkodstabellen i `README.md` beskriver kod 6 som
"Fel vid filhantering".

## 5. Tre svenska Conventional Commit-förslag

| # | Första rad | Tecken |
|---|---|---|
| 1 | `fix: hantera filfel vid läsning och skrivning av rapport` | 56 |
| 2 | `fix: avsluta med exit-kod 6 vid filfel i stället för traceback` | 62 |
| 3 | `fix: läs loggfil med errors="replace" och fånga OSError i main` | 62 |

Alla tre kontrollerades maskinellt: längd under 72 tecken, typ i den tillåtna
listan, ingen avslutande punkt, gemen inledning på beskrivningen och svensk
text. Typen blev `fix` i alla tre eftersom ändringen i grunden är en
felhanteringsfix; testerna och README är stödjande delar av samma ändring.

### Varför förslag 2 bedömdes bäst

- **Täcker hela diffen.** Både läsfelet (mapp som loggfil) och skrivfelet
  (saknad output-mapp) slutar i exit-kod 6. Det är ändringens röda tråd och
  syns även i README-uppdateringen.
- **Rätt abstraktionsnivå.** Den beskriver beteendet användaren ser – en
  bestämd exit-kod och inget traceback – i stället för implementationen.
- **Korrekt exit-kod.** Till skillnad från det ursprungliga meddelandet anger
  den kod 6, vilket stämmer med koden.
- **Följer formatet.** Ingen scope-parentes, eftersom skillen anger
  `<typ>: <beskrivning>`.

Förslag 1 är godkänt men vagare: det säger inte vilket resultat filfelet leder
till. Förslag 3 läcker implementation (`errors="replace"`, `OSError`) och
nämner bara halva ändringen.

Rekommenderat meddelande, med kort förklarande text eftersom *varför* inte
framgår av diffen:

```
fix: avsluta med exit-kod 6 vid filfel i stället för traceback

Fångar IsADirectoryError och övriga OSError när loggfilen läses och
läser filen med errors="replace" så att tecken i annan kodning inte
avbryter analysen. Testerna täcker båda fallen.
```

## 6. Upptäckt: fel exit-kod i det ursprungliga meddelandet

Det meddelande som faktiskt användes i `22881f1f` var:

```
fix: hantera filfel utan traceback och exit-kod 1
```

Formen uppfyller skillens krav (49 tecken, giltig typ, svenska), men innehållet
är felaktigt: ändringen inför exit-kod **6**, inte 1. I LogSiren betyder kod 1
att misstänkta inloggningsmönster hittades, alltså något helt annat än ett
filfel.

Det här är precis den typen av fel som skillens steg 1 ska fånga: den som har
läst diffen ser att `sys.exit(EXIT_IO_ERROR)` anropas och att README säger
exit-kod 6. Utan diffen är det lätt att gissa fel på en sifferuppgift.

## 7. Verifiering av varje instruktion

| Instruktion i `SKILL.md` | Hur den verifierades | Utfall |
|---|---|---|
| 1. Kör `git diff --staged` och läs ändringarna | Kommandot kördes men gav tomt utfall; diffen togs i stället fram skrivskyddat och korsverifierades | Delvis uppfylld – se avsnitt 8 |
| 2. `<typ>: <kort beskrivning på svenska>` med typ i tillåten lista | Skript kontrollerade typ mot listan; typ valdes utifrån diffens huvudsakliga innehåll | Uppfylld – alla tre förslag använder `fix:` |
| 3a. Första raden under 72 tecken | `len()` på varje första rad | Uppfylld – 56, 62 och 62 tecken |
| 3b. Beskrivning på svenska | Förslagen skrevs på svenska, i linje med `AGENTS.md` | Uppfylld |
| 3c. Förklarande text bara om anledningen inte är uppenbar | Kroppstext lades bara på det rekommenderade förslaget och bara för att förklara *varför* | Uppfylld |
| 4. Visa meddelandet och vänta på godkännande innan commit | Meddelandena visades som förslag; ingen `git commit` kördes, ingen branch och ingen PR skapades | Uppfylld |

Projektkonventioner som kontrollerades samtidigt:

- commit-meddelanden på svenska enligt `AGENTS.md`,
- exit-koderna 0–6 behåller sina betydelser,
- README dokumenterar det ändrade beteendet.

CI (`.github/workflows/security-checks.yml`) kör Bandit, pip-audit och Gitleaks.
Det finns ingen automatisk kontroll av commit-format, och historiken är
blandad med engelska och icke-Conventional-meddelanden. Skillen är därför den
styrande normen, inte CI.

## 8. Begränsning: inget var staged

Skillens första steg förutsätter staged ändringar, men repot hade en ren
arbetsträd (`git status --porcelain` gav ingen utdata). Det gick alltså inte att
köra `git diff --staged` mot en verklig pågående ändring.

Konsekvenser och hur det hanterades:

- Testet kunde inte mäta hur skillen fungerar i sitt normalflöde, det vill säga
  direkt på en staging-yta. I stället användes en historisk commit som redan
  var känd och avgränsad.
- Diffen rekonstruerades skrivskyddat utanför projektkatalogen och
  korsverifierades mot GitHub-API:et, så innehållet är detsamma som en staging-diff
  skulle ha visat.
- Skillen prövades därför på analys, format och längdkontroll, men inte på
  själva övergången från staging till commit.

En naturlig fortsättning är att upprepa testet med en verklig, staged ändring
och då även verifiera steg 4 fullt ut, det vill säga att inget commit skapas
förrän meddelandet har godkänts.
