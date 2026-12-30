# Praktiskt test av Agent Skill `log-triage`

**Testobjekt:** `skills/log-triage/SKILL.md`
**Verktyg under test:** `log_monitor.py` 1.0.0
**Datum:** 2026-12-30
**Typ:** Fiktivt test – inga verkliga händelser, inga verkliga system och ingen verklig angripare ingår.

## Syfte

Testet undersöker om Agent Skill `log-triage` går att följa i praktiken: att en agent kan läsa skillen, tillämpa dess arbetsflöde på ett larm och producera en incidentrapport med allvarlighetsbedömning, risker och åtgärder. Testet undersöker också om `log_monitor.py` ger det larm som skillen förutsätter.

Skillfilen lästes i sin helhet och följdes steg för steg. Samtliga fyra steg i arbetsflödet samt frontmatter-instruktionen ("används efter `log_monitor.py` och ett eller flera larm") tillämpades.

## Testscenario

Följande fiktiva logghändelser användes:

- 10 misslyckade inloggningsförsök från `203.0.113.42` under 2 minuter
- Därefter en lyckad inloggning från samma adress
- Samtliga händelser gäller användaren `testuser`

Loggradsformatet följer `log_monitor.py`:s förväntade format `TIMESTAMP IP ANVÄNDARNAMN STATUS`:

```
2026-12-30 22:00:00 203.0.113.42 testuser FAILED
2026-12-30 22:00:12 203.0.113.42 testuser FAILED
2026-12-30 22:00:24 203.0.113.42 testuser FAILED
2026-12-30 22:00:36 203.0.113.42 testuser FAILED
2026-12-30 22:00:48 203.0.113.42 testuser FAILED
2026-12-30 22:01:00 203.0.113.42 testuser FAILED
2026-12-30 22:01:12 203.0.113.42 testuser FAILED
2026-12-30 22:01:24 203.0.113.42 testuser FAILED
2026-12-30 22:01:36 203.0.113.42 testuser FAILED
2026-12-30 22:01:48 203.0.113.42 testuser FAILED
2026-12-30 22:02:30 203.0.113.42 testuser SUCCESS
```

Underlaget matades in via process substitution (`--file <(...)`), så ingen temporär loggfil skapades på disk.

## RFC 5737-testadressens betydelse

`203.0.113.42` ligger i `203.0.113.0/24`, som är **TEST-NET-3** i RFC 5737 och reserverat för dokumentation och exempel. Adressen kan inte routas på internet och kan inte attribueras till någon verklig värd eller angripare.

Det får tre konsekvenser för rapporten:

1. Adressen ska beskrivas som en **testadress**, inte som en extern angripar-IP.
2. **Ingen verklig blockering rekommenderas.** Det finns ingen trafik att blockera och ingen motpart att stänga ute. Blockering i brandvägg är rätt åtgärd i ett verkligt fall med en extern, okänd adress och pågående attack – rutinen kan beskrivas och testas i labbmiljö, men ska inte tillämpas på denna adress.
3. Skillens kriterium "känd/intern eller extern/okänd" **kan inte bedömas** utifrån adressen, eftersom ett dokumentationsintervall inte säger något om intern eller extern tillhörighet. Kriteriet är därför neutralt i testet men skulle höja allvarlighetsgraden i ett verkligt fall.

## Testresultat från `log_monitor.py`

### A. Larmet som verktyget faktiskt producerade

Körning med `--threshold 10 --window 120`, valt för att hela serien ska rymmas i ett larm:

```
$ python log_monitor.py --file <(...) --threshold 10 --window 120
[*] Analyserade 11 giltiga rader (0 rader hoppades över).
[!!!] LARM: 10 misslyckade inloggningsförsök från 203.0.113.42 mellan 2026-12-30 22:00:00 och 2026-12-30 22:01:48 (användarnamn: testuser)
exit=1
```

JSON-format gav motsvarande strukturerade larm:

```json
[
  {
    "ip": "203.0.113.42",
    "count": 10,
    "first_attempt": "2026-12-30 22:00:00",
    "last_attempt": "2026-12-30 22:01:48",
    "usernames": ["testuser"]
  }
]
```

Exit-kod 1 motsvarar "Misstänkta inloggningsmönster upptäcktes" enligt README:s exitkodstabell.

### B. Standardkonfigurationen gav två larm, inte ett

Med repo-standard `-t 5 -w 60` splittras samma attack i två larm:

```
[!!!] LARM: 5 misslyckade inloggningsförsök ... 22:00:00 och 22:00:48
[!!!] LARM: 5 misslyckade inloggningsförsök ... 22:01:00 och 22:01:48
exit=1
```

Larmbilden beror alltså på vald tröskel. Antalet larm är inte detsamma som antalet attacker.

### C. Den lyckade inloggningen larmar inte

Körning med enbart SUCCESS-raden:

```
$ python log_monitor.py --file <(printf '2026-12-30 22:02:30 203.0.113.42 testuser SUCCESS\n')
[*] Analyserade 1 giltiga rader (0 rader hoppades över).
[OK] Inga misstänkta mönster upptäcktes.
exit=0
```

Den lyckade inloggningen analyserades därför **separat**, i enlighet med SKILL.md steg 3: "Kontrollera om något inloggningsförsök lyckades (SUCCESS) från samma IP strax efter larmet". Verktyget detekterade FAILED-serien; korrelationen med SUCCESS är en manuell analys som skillen föreskriver.

### D. Frekvensberäkning

| Mått | Värde |
|---|---|
| Försök | 10 |
| Tidsåtgång | 108 s (22:00:00–22:01:48) |
| Frekvens | **5,56 försök/minut** |
| Standardtröskel | 5 försök per 60 s = 5,00 försök/minut |
| Skillnad mot tröskel | **+11 %** – marginellt över, inte dubbelt |
| Max antal försök i något 60-sekundersfönster | 6 |
| Första larm vid standardtröskel | försök nr 5 (t = 48 s) |

## Incidentanalys enligt SKILL.md

### Steg 1 – Läs larmraden

| Fält | Värde |
|---|---|
| IP-adress | `203.0.113.42` – testadress, RFC 5737 TEST-NET-3 |
| Antal försök | 10 |
| Tidsfönster | 108 s, ett försök var 12:e sekund |
| Konto | `testuser` (specifikt namngivet konto) |
| Efterföljande händelse | SUCCESS 22:02:30, samma adress och konto |

### Steg 2 – Allvarlighetsbedömning

**Bedömning för scenariot om det vore verkligt: HÖG.** Kritiskt om `testuser` har administrativa rättigheter eller åtkomst till känsliga system. Som fiktivt test är den faktiska risken noll.

| Kriterium | Observation | Effekt |
|---|---|---|
| Antal försök inom hur kort tid | 5,56/min mot tröskel 5,00/min = +11 %, max 6 försök i ett 60-sekundersfönster | Höjer **marginellt** |
| Generiskt konto eller specifikt konto | Riktat mot namngivet konto `testuser`, inte `admin`/`root` | Höjer – tyder på att giltigt användarnamn redan är känt |
| Känd/intern eller extern/okänd adress | Kan inte bedömas – adressen är reserverad för dokumentation | Neutral i testet, höjer i ett verkligt fall |

Den avgörande faktorn är inte frekvensen, som bara ligger strax över tröskeln, utan **den lyckade inloggningen 42 sekunder efter sista misslyckade försök**. I ett verkligt scenario är det det starkaste tecknet på att kontot är övertaget.

De jämna 12-sekundersintervallen ser maskinella ut och talar för ett automatiserat verktyg snarare än en användare som skrivit fel lösenord. Detta är en hypotes som bör verifieras, inte en slutsats. En alternativ förklaring som måste uteslutas är att `testuser` själv orsakat försöken, till exempel via ett skript med sparat gammalt lösenord.

### Steg 3 – Åtgärder

**Om adressen:** blockera inte `203.0.113.42`. Se avsnittet om RFC 5737 ovan.

**Omedelbart – behandla scenariot som kontokompromiss**

1. Tvinga lösenordsbyte för `testuser`, avsluta aktiva sessioner, återkalla tokens och API-nycklar, kontrollera MFA-status.
2. Eskalera till systemadministratör eller säkerhetsansvarig, särskilt om kontot är känsligt eller delat.

**Utredning**

3. Granska vad som hände efter 22:02:30: sessionsloggar, sudo-kommandon, filåtkomst och utgående trafik.
4. Sök brett i loggarna: alla SUCCESS-poster från samma adress, andra användarnamn och angränsande adresser.
5. Säkra bevis: loggutdrag, tidsstämplar och kontrollsumma före loggrotation.

**Uppföljning och härdning**

6. Dokumentera händelsen med tid, adress, konto, åtgärd och ansvarig – SKILL.md steg 3, fjärde punkten.
7. Inför rate limiting, kontoutlåsning, MFA och larm på sekvensen många FAILED följt av SUCCESS.
8. Verifiera med användaren om inloggningen kan vara legitim innan ärendet stängs.

## Tre identifierade detektionsluckor

Testet visade tre begränsningar i `log_monitor.py` som påverkar hur skillens arbetsflöde kan följas. Ingen av dem åtgärdades i denna ändring – posten dokumenterar enbart observationer.

### Lucka 1 – Lyckad inloggning larmar inte

`detect_brute_force` bearbetar endast poster med status `FAILED` och hoppar över allt annat. En SUCCESS-rad varken larmar eller påverkar ett befintligt larm. Körning C ovan visar att en enskild SUCCESS-rad ger "Inga misstänkta mönster upptäcktes" och exit-kod 0.

**Konsekvens:** den mest intressanta händelsen i ett brute-force-förlopp – att attacken lyckades – måste upptäckas manuellt. Skillen beskriver korrelationen i steg 3, men verktyget stöder den inte.

### Lucka 2 – Larmbilden beror på vald tröskel

Samma attack gav ett larm med 10 försök vid `-t 10 -w 120` men två larm med 5 försök vardera vid standard `-t 5 -w 60`. Räknaren nollställs efter varje larm, vilket enligt koden är avsiktligt för att undvika upprepade larm om samma attack, men det innebär att en lång serie delas upp i flera larm.

**Konsekvens:** antalet larm säger inget om antalet attacker. En analytiker som enbart räknar larm underskattar omfattningen.

### Lucka 3 – Långsamma attacker når aldrig tröskeln

Ett förlopp med färre än 5 försök per 60 sekunder triggar aldrig larm, oavsett hur länge det pågår. En angripare som sprider ut försöken över tid undviker detektion helt.

**Konsekvens:** verktyget fångar snabba brute-force-attacker men inte långsam password spraying.

## Verifiering av skillens instruktioner

| SKILL.md | Instruktion | Utfört i testet |
|---|---|---|
| Frontmatter | Används efter `log_monitor.py` och ett eller flera larm | Verktyget kört, larm erhölls, exit-kod 1 |
| Steg 1 | Läs larmraden: IP, antal försök, tidsfönster, användarnamn | Tabell under Steg 1 |
| Steg 2, punkt 1 | Antal försök inom hur kort tid | 5,56 försök/minut, +11 % mot tröskel |
| Steg 2, punkt 2 | Generiskt konto eller specifikt användarkonto | `testuser` = specifikt konto |
| Steg 2, punkt 3 | Känd/intern eller extern/okänd adress | Bedömd som ej bedömbar (testadress), med regel för verkligt fall |
| Steg 3, punkt 1 | Blockera adressen om extern och pågående | Rutin beskriven; ingen blockering rekommenderas för testadressen |
| Steg 3, punkt 2 | Kontrollera SUCCESS från samma adress efter larmet | SUCCESS 22:02:30 identifierad och analyserad separat |
| Steg 3, punkt 3 | Eskalera om kontot är känsligt | Åtgärd 2 |
| Steg 3, punkt 4 | Dokumentera tid, IP, konto, åtgärd | Åtgärd 6 och denna rapport |
| Steg 4 | Kort och tydligt, i stil med en incidentrapport | Rapportformat med tabeller och prioriterade åtgärder |

Skillens arbetsflöde gick att följa utan tolkningstvivel. Den enda friktionen var att steg 3, punkt 2 kräver manuellt arbete som verktyget inte stöder, vilket beskrivs i lucka 1.

## Vad som inte ändrades

Testet var läsande och analyserande. Inga produktionsfiler ändrades under testet: `log_monitor.py`, `generate_logs.py`, `test_log_monitor.py`, `requirements.txt` och `skills/`-katalogen lämnades orörda. Inga loggfiler skapades på disk eftersom underlaget matades in via process substitution. Kontroll med `git status --porcelain` gav noll rader efter testet.

Den enda ändringen i repositoryt är denna dokumentationsfil samt en hänvisning i `README.md`.
