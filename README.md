# LogSiren

LogSiren är ett Python-baserat loggövervakningsverktyg som analyserar loggfiler och upptäcker misstänkta inloggningsmönster, till exempel upprepade misslyckade inloggningsförsök (brute-force-attacker). När ett misstänkt mönster upptäcks genereras ett larm.

## Syfte och mål

Projektet är inspirerat av mitt tidigare arbete inom trafikledning på SL, där realtidsövervakning och larmhantering var en central del av arbetet. Målet med LogSiren är att bygga ett enkelt men robust verktyg som automatiskt kan upptäcka ett vanligt angreppsmönster - brute-force-attacker mot inloggningar - genom att analysera loggfiler och slå larm när ett misstänkt mönster uppstår inom ett tidsfönster.

## Flödesschema

```mermaid
flowchart TD
    A[Läs loggfil rad för rad] --> B{Giltig rad?}
    B -- Nej --> C[Hoppa över rad]
    B -- Ja --> D{Status = FAILED?}
    D -- Nej --> E[Gå till nästa rad]
    D -- Ja --> F[Lägg till försök i IP:ns tidsfönster]
    F --> G{Antal försök över gränsvärde?}
    G -- Nej --> E
    G -- Ja --> H[Skapa larm]
    H --> I[Nollställ räknare för den IP:n]
    I --> E
    E --> J{Fler rader kvar?}
    J -- Ja --> B
    J -- Nej --> K[Skriv ut / spara larmrapport]
```

## Systemkrav, installation och användning

**Krav:** Python 3.8 eller senare (inga externa bibliotek krävs, endast standardbiblioteket)

**Installation:**
```bash
git clone https://github.com/Katajunabtahi/Log-Siren.git
cd Log-Siren
chmod +x log_monitor.py generate_logs.py
```

**Användning:**
```bash
# Generera en testloggfil med normal trafik + en simulerad attack
./generate_logs.py -o sample.log

# Analysera loggfilen
./log_monitor.py -f sample.log

# Spara larmrapporten till en fil
./log_monitor.py -f sample.log -o alert-report.txt
```

Loggfilen läses som UTF-8. Tecken som inte kan tolkas ersätts, så att enstaka tecken i en annan kodning inte avbryter analysen. Om `--file` pekar på en mapp, eller om rapporten inte kan sparas (t.ex. när mappen i `--output` saknas), avslutas scriptet med ett tydligt felmeddelande och exit-kod 6 i stället för en traceback.

## Flaggförklaringar

**log_monitor.py**
| Flagga | Beskrivning | Standardvärde |
|---|---|---|
| `-f`, `--file` | Sökväg till loggfilen som ska analyseras (obligatorisk) | - |
| `-t`, `--threshold` | Antal misslyckade försök som krävs för ett larm | 5 |
| `-w`, `--window` | Tidsfönster i sekunder att leta mönster inom | 60 |
| `-o`, `--output` | Valfri sökväg att spara larmrapporten till | - |
| `--format` | Utdataformat: `text` eller `json` | text |
| `--version` | Visa scriptets version och avsluta | - |

`--threshold` och `--window` måste vara positiva heltal (minst 1), annars avslutas scriptet med exit-kod 2.

**generate_logs.py**
| Flagga | Beskrivning | Standardvärde |
|---|---|---|
| `-o`, `--output` | Sökväg att spara den genererade loggfilen till | sample.log |
| `-n`, `--normal-count` | Antal normala loggrader att generera | 30 |
| `-a`, `--attack-attempts` | Antal misslyckade försök i den simulerade attacken | 8 |
| `--attacker-ip` | IP-adress som används för attacken | 203.0.113.42 |

## Skärmdump

Här visas LogSiren när programmet körs i Kali Linux.

![LogSiren när det körs](screenshot.png)

## Exitkoder

| Kod | Betydelse |
|---|---|
| 0 | Analysen genomfördes utan larm |
| 1 | Misstänkta inloggningsmönster upptäcktes |
| 2 | Ogiltiga argument |
| 3 | Loggfilen kunde inte hittas |
| 4 | Behörighet saknas |
| 5 | Miljön stöds inte |
| 6 | Fel vid filhantering (t.ex. mapp som loggfil eller rapport som inte kan sparas) |

Agent Skills

Projektet innehåller två återanvändbara Agent Skills i katalogen skills/.

1. log-triage

Vägleder AI-agenter vid analys av loggar och säkerhetslarm. Hjälper agenten att bedöma allvarlighetsgrad, identifiera misstänkta inloggningsmönster och föreslå lämpliga åtgärder.

2. commit-message

Vägleder AI-agenter vid skapande av tydliga commit-meddelanden enligt Conventional Commits. Innehåller instruktioner om format, språk och mänskligt godkännande.

Ett praktiskt test av skillen finns dokumenterat i [docs/agent-skill-tests/commit-message-test.md](docs/agent-skill-tests/commit-message-test.md).

Användning och verifiering

Skills fungerar som instruktioner för att göra AI-agenters arbete mer konsekvent och granskningsbart. Resultatet verifieras genom kodgranskning, relevanta tester och kontroll av commit-meddelanden.

I PR #13 dokumenterades i efterhand hur dessa skills relaterar till arbetet. Det finns ingen bekräftelse på att OpenHands använde dem under själva implementationen.

CI och säkerhetskontroller

Repot kör GitHub Actions-arbetsflödet `Security Checks` vid push och pull request mot `main`. Arbetsflödet kör Bandit, pip-audit och Gitleaks. Historiken bakom de tre misslyckade körningarna och de efterföljande lyckade körningarna finns dokumenterad i [docs/ci-history.md](docs/ci-history.md).

Praktiskt test

Ett praktiskt test av `log-triage` finns i [docs/agent-skill-tests/log-triage-test.md](docs/agent-skill-tests/log-triage-test.md). Testet är fiktivt och beskriver hur skillens arbetsflöde följdes på ett simulerat brute-force-larm, vilka testresultat `log_monitor.py` gav och tre detektionsluckor som identifierades.
