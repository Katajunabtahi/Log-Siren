# CI-historik för arbetsflödet Security Checks

Den här rapporten dokumenterar historiken för GitHub Actions-arbetsflödet `Security Checks` i
[Katajunabtahi/Log-Siren](https://github.com/Katajunabtahi/Log-Siren). Rapporten beskriver de tre
historiska misslyckade körningarna, vilket steg som misslyckades och varför, vilka commits som
åtgärdade problemen samt de efterföljande lyckade körningarna.

## Sammanfattning

- Arbetsflödet `Security Checks` (workflow-ID 471416579) består av stegen **Bandit**,
  **pip-audit** och **Gitleaks**.
- GitHub Actions redovisar **29 körningar** för arbetsflödet: **3 misslyckade** och
  **26 lyckade**.
- De tre misslyckade körningarna inträffade 2026-12-28 i arbetet med PR #2
  (`ci/security-pipeline`). Orsakerna var Bandit B311-varningar, felaktig omfattning för
  pip-audit och saknad Git-historik för Gitleaks.
- Alla tre problemen åtgärdades inom samma PR. Sedan den sista fixen har samtliga körningar
  lyckats. Den senaste lyckade körningen är
  [52865537050](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52865537050).

## Metod och källor

Underlaget är hämtat från GitHubs REST-API och från Actions-loggarna för de misslyckade
körningarna:

- `GET /repos/Katajunabtahi/Log-Siren/actions/workflows` – ett arbetsflöde: `Security Checks`,
  id 471416579, fil `.github/workflows/security-checks.yml`
- `GET /repos/Katajunabtahi/Log-Siren/actions/workflows/471416579/runs` – 29 körningar
  (`failure`: 3, `success`: 26)
- `GET /repos/Katajunabtahi/Log-Siren/actions/runs/<id>/jobs` – vilket steg som misslyckades
- `GET /repos/Katajunabtahi/Log-Siren/actions/runs/<id>/logs` – loggutdrag för de misslyckade
  stegen
- `GET /repos/Katajunabtahi/Log-Siren/commits/<sha>` – innehållet i de commits som åtgärdade
  problemen
- Lokal läsning av `.github/workflows/security-checks.yml` på `main` (commit `9fe7aa2`)

Alla tidsangivelser är UTC. Datainsamlingen gjordes 2026-12-31.

> **Observera:** siffrorna i rapporten är en ögonblicksbild från datainsamlingen 2026-12-31.
> Antalet körningar ökar över tid, eftersom arbetsflödet körs vid varje push och pull request
> mot `main`. De tre misslyckade körningarna och de commits som åtgärdade dem ändras däremot
> inte.

## De tre misslyckade körningarna

| Körnings-ID | Datum (UTC) | Gren / commit | Misslyckat steg | Verifierad orsak |
|---|---|---|---|---|
| [52278080929](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52278080929) | 2026-12-28 10:41:55 | `ci/security-pipeline` / `a5ab807` | `Run Bandit (statisk säkerhetsanalys av koden)` | Fem B311-varningar i `generate_logs.py` (rad 46, 47, 48, 49 och 58) för anrop till `random`. Bandit avslutade med exit-kod 1. |
| [52279071873](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52279071873) | 2026-12-28 10:48:15 | `ci/security-pipeline` / `e0b98e8` | `Run pip-audit (sårbarheter i beroenden)` | `pip-audit` kördes utan `-r` och skannade hela CI-miljöns paket. Loggen visar tre kända sårbarheter i `setuptools 79.0.1` (`PYSEC-2026-3447` två gånger, `GHSA-xmj3-9gf7-h52w`), vilket gav exit-kod 1. |
| [52281166305](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52281166305) | 2026-12-28 11:01:50 | `ci/security-pipeline` / `3acbb4e` | `Run Gitleaks (skanna efter läckta hemligheter)` | Checkout gjordes som grund klon (`fetch-depth: 1`). Gitleaks kunde därför inte jämföra commits: `fatal: ambiguous argument 'a5ab807…^..3acbb4e…': unknown revision or path not in the working tree`, följt av `ERROR: Unexpected exit code [1]`. |

### Detaljer per körning

**1. 52278080929 – Bandit B311**

- Utlöstes av commit `a5ab807` ("Lägg till CI-pipline med Bandits, pip-audit och Gitleaks"),
  som införde arbetsflödet.
- Stegen `Run pip-audit` och `Run Gitleaks` hoppades över eftersom Bandit-steget misslyckades.
- Loggen visar fem separata B311-poster ("Standard pseudo-random generators are not suitable for
  security/cryptographic purposes") och sammanfattningen `Low: 5`, samt
  `##[error]Process completed with exit code 1`.

**2. 52279071873 – pip-audit med fel omfattning**

- Utlöstes av commit `e0b98e8` ("Åtgärda Bandit B311-varningar i generate_logs.py med nosec och
  motivering"). Bandit-steget passerade i den här körningen med `No issues identified` och
  `5` potentiella problem undertryckta via `#nosec`.
- Steget `Run Gitleaks` hoppades över eftersom pip-audit-steget misslyckades.
- Loggen visar `Found 3 known vulnerabilities in 1 package` för `setuptools 79.0.1` och
  `##[error]Process completed with exit code 1`.

**3. 52281166305 – Gitleaks utan Git-historik**

- Utlöstes av commit `3acbb4e` ("Begränsa pip-audit till projektets egna beroenden via
  requirements.txt"). Både Bandit och pip-audit passerade i den här körningen
  (`No known vulnerabilities found`).
- Gitleaks körde `gitleaks detect … --log-opts=--no-merges --first-parent a5ab807^..3acbb4e`.
  Eftersom den grunda klonen saknade historiken blev resultatet
  `failed to scan Git repository error="stderr is not empty"`, en ofullständig skanning och
  `##[error]ERROR: Unexpected exit code [1]`.

## Vilka commits som åtgärdade respektive problem

| Problem | Commit | Ändring | Verifiering |
|---|---|---|---|
| Bandit B311-varningar | `e0b98e8` – "Åtgärda Bandit B311-varningar i generate_logs.py med nosec och motivering" | `# nosec B311` med motivering på de fem `random`-anropen i `generate_logs.py`, samt en förklaring i modulens docstring | Körning 52279071873: Bandit rapporterar `No issues identified` och `5` problem undertryckta |
| Felaktig omfattning för pip-audit | `3acbb4e` – "Begränsa pip-audit till projektets egna beroenden via requirements.txt" | Steget ändrat från `pip-audit` till `pip-audit -r requirements.txt`, och `requirements.txt` tillagd (projektet har inga externa beroenden) | Körning 52281166305: `No known vulnerabilities found` |
| Saknad Git-historik för Gitleaks | `b87bbcb` – "Hämta full git-historik i checkout så Gitleaks kan jämföra commits" | `actions/checkout@v4` fick `with: fetch-depth: 0` | Körning 52282204283: hela körningen lyckad, alla tre stegen gröna |

PR #2 (`ci/security-pipeline`) slogs samman till `main` som `df6c15c` 2026-12-28 11:09:40, det
vill säga efter att den sista fixen verifierats i körning 52282204283.

## Problemens status i nuvarande workflow

Följande är verifierat genom att läsa `.github/workflows/security-checks.yml` på `main`
(commit `9fe7aa2`):

- `actions/checkout@v4` körs med `fetch-depth: 0`.
- Steget `Run Bandit (statisk säkerhetsanalys av koden)` kör `bandit -r . -x ./.git`.
- Steget `Run pip-audit (sårbarheter i projektets egna beroenden)` kör
  `pip-audit -r requirements.txt`.
- Steget `Run Gitleaks (skanna efter läckta hemligheter)` kör `gitleaks/gitleaks-action@v2`.

Arbetsflödet triggas av `push` och `pull_request` mot `main`. Samtliga tre steg har passerat i
alla de 26 lyckade körningarna, inklusive den senaste (52865537050), där stegen Bandit,
pip-audit och Gitleaks var för sig redovisas som `success`.

## De efterföljande lyckade körningarna

Efter de tre misslyckade körningarna följer 26 körningar som alla lyckats (körningsnummer 4–29):

| Körnings-ID | # | Datum (UTC) | Händelse | Gren | Commit |
|---|---|---|---|---|---|
| [52282204283](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52282204283) | 4 | 2026-12-28 11:08:16 | `pull_request` | `ci/security-pipeline` | `b87bbcb` |
| [52282436508](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52282436508) | 5 | 2026-12-28 11:09:43 | `push` | `main` | `df6c15c` |
| [52289681934](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52289681934) | 6 | 2026-12-28 11:55:26 | `push` | `main` | `4239628` |
| [52291371473](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52291371473) | 7 | 2026-12-28 12:06:17 | `pull_request` | `fix/issue-1-validate-args` | `1cc22be` |
| [52309607284](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52309607284) | 8 | 2026-12-28 13:56:05 | `push` | `main` | `cc176e3` |
| [52316985613](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52316985613) | 9 | 2026-12-28 14:37:32 | `pull_request` | `test/unit-tests-log-monitor` | `83d11db` |
| [52317156554](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52317156554) | 10 | 2026-12-28 14:38:33 | `push` | `main` | `363d8d9` |
| [52326659127](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52326659127) | 11 | 2026-12-28 15:31:17 | `pull_request` | `feat/json-output` | `8324117` |
| [52326844218](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52326844218) | 12 | 2026-12-28 15:32:19 | `push` | `main` | `9098f44` |
| [52381818350](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52381818350) | 13 | 2026-12-28 20:44:02 | `pull_request` | `feat/version-flag` | `9cb9245` |
| [52382085097](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52382085097) | 14 | 2026-12-28 20:45:33 | `push` | `main` | `d74bb7c` |
| [52610276037](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52610276037) | 15 | 2026-12-29 20:45:54 | `pull_request` | `feat/environment-check` | `bfd0aba` |
| [52610498210](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52610498210) | 16 | 2026-12-29 20:47:10 | `push` | `main` | `12f9820` |
| [52705685805](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52705685805) | 17 | 2026-12-30 07:45:48 | `push` | `main` | `d291905` |
| [52819672048](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52819672048) | 18 | 2026-12-30 19:05:45 | `push` | `main` | `000e90a` |
| [52820138589](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52820138589) | 19 | 2026-12-30 19:08:25 | `push` | `main` | `4b6ba8f` |
| [52822449689](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52822449689) | 20 | 2026-12-30 19:21:47 | `push` | `main` | `422bb25` |
| [52829726313](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52829726313) | 21 | 2026-12-30 20:04:48 | `push` | `main` | `5fe42b5` |
| [52834659622](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52834659622) | 22 | 2026-12-30 20:33:52 | `push` | `main` | `7bd0c5f` |
| [52854660937](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52854660937) | 23 | 2026-12-30 22:38:19 | `pull_request` | `fix/file-errors-exit-code` | `22881f1` |
| [52854927526](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52854927526) | 24 | 2026-12-30 22:40:09 | `push` | `main` | `322d141` |
| [52856871941](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52856871941) | 25 | 2026-12-30 22:53:05 | `push` | `main` | `cb2259c` |
| [52859137374](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52859137374) | 26 | 2026-12-30 23:08:15 | `pull_request` | `docs/log-triage-test` | `2c3dde9` |
| [52862700989](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52862700989) | 27 | 2026-12-30 23:32:19 | `pull_request` | `docs/commit-message-skill-test` | `c06f359` |
| [52865508351](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52865508351) | 28 | 2026-12-30 23:51:55 | `push` | `main` | `43db89f` |
| [52865537050](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52865537050) | 29 | 2026-12-30 23:52:07 | `push` | `main` | `9fe7aa2` |

Totalt 26 lyckade körningar.

### Anmärkning om antalet

Uppdraget angav 24 lyckade körningar. Det antalet går inte att återskapa från GitHubs API:
arbetsflödet redovisar 29 körningar totalt, varav 3 `failure` och 26 `success`. Summeringen
3 + 26 = 29 stämmer med det totala antalet. En möjlig förklaring till skillnaden är att två
körningar (52282204283 och 52282436508, det vill säga den första lyckade fix-körningen och
merge-körningen för PR #2) har undantagits i en tidigare sammanställning, men det är en
**obekräftad hypotes** och inget som framgår av API-datan.

## Representativa lyckade körningar

- [52282204283](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52282204283) –
  första lyckade körningen (2026-12-28 11:08:16), den som verifierade den sista fixen.
- [52282436508](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52282436508) –
  första lyckade körningen på `main` efter sammanslagningen av PR #2 (2026-12-28 11:09:43).
- [52865537050](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52865537050) –
  senaste lyckade körningen (2026-12-30 23:52:07), på `main`, commit `9fe7aa2`.

## Verifierade fakta och slutsatser

**Verifierade fakta** (direkt utläsbara ur API-svar, loggar och filer):

- Arbetsflödet `Security Checks` har 29 körningar: 3 med `conclusion: failure` och 26 med
  `conclusion: success`.
- Körning 52278080929 misslyckades i Bandit-steget, körning 52279071873 i pip-audit-steget och
  körning 52281166305 i Gitleaks-steget.
- Loggarna innehåller de citerade felmeddelandena: fem B311-poster, tre sårbarheter i
  `setuptools 79.0.1` samt `ambiguous argument`/`Unexpected exit code [1]` för Gitleaks.
- Commits `e0b98e8`, `3acbb4e` och `b87bbcb` har det innehåll som beskrivs i tabellen ovan.
- Nuvarande workflow-fil på `main` innehåller Bandit, pip-audit och Gitleaks samt
  `fetch-depth: 0` och `pip-audit -r requirements.txt`.
- Den senaste lyckade körningen är 52865537050.

**Slutsatser** (tolkningar som bygger på flera källor och därför inte är direkta avläsningar):

- Att varje fix verkligen löste sitt problem – slutsatsen stöds av att nästa körning passerade
  det tidigare misslyckade steget.
- Att arbetsflödet varit stabilt sedan 2026-12-28 – slutsatsen stöds av att 26 körningar i följd
  lyckats.
- Att skillnaden mellan 24 och 26 beror på ett urval i en tidigare sammanställning – detta är
  en hypotes, inte verifierat.

## Länkar

Misslyckade körningar:

- [52278080929](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52278080929) – Bandit
- [52279071873](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52279071873) – pip-audit
- [52281166305](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52281166305) – Gitleaks

Lyckade körningar (representativa):

- [52282204283](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52282204283)
- [52282436508](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52282436508)
- [52865537050](https://github.com/Katajunabtahi/Log-Siren/actions/runs/52865537050)

Övrigt:

- [Pull request #2 – ci/security-pipeline](https://github.com/Katajunabtahi/Log-Siren/pull/2)
- [Arbetsflödesfilen security-checks.yml](https://github.com/Katajunabtahi/Log-Siren/blob/main/.github/workflows/security-checks.yml)
