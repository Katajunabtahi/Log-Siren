# AGENTS.md

Detta dokument beskriver hur AI-agenter (i detta fall Claude) har använts under utvecklingen av LogSiren, samt riktlinjer för eventuella framtida AI-agenter som bidrar till projektet.

## Human-in-the-loop-arbetsflöde

AI-agenten har **aldrig haft direkt åtkomst** till utvecklingsmiljön (min Kali Linux-VM). Allt arbete har följt samma mönster genomgående:

1. Jag och AI-agenten diskuterar vad som ska byggas och varför, inklusive vilka avvägningar som finns
2. AI-agenten föreslår kod eller terminalkommandon, med förklaring till varje steg
3. Jag granskar förslaget, skriver/kör det själv i min egen terminal eller editor
4. Jag rapporterar tillbaka resultatet (terminalutskrift, felmeddelanden, osv.)
5. AI-agenten analyserar resultatet tillsammans med mig och föreslår nästa steg, eller hjälper till att felsöka om något gick fel

Detta säkerställer att jag förstår och själv kan förklara varje del av koden, samtidigt som AI-agenten bidrar med kunskap, bästa praxis och felsökningsstöd.

## AI-agentens bidrag i detta projekt

- Hjälpte till att designa kärnlogiken för brute-force-detektion (sliding window per IP-adress)
- Föreslog CLI-flaggor, felkoder och kodstruktur
- Bidrog till README.md, denna fil, och VISION.md i samråd med mig
- Bidrar med minst en Pull Request som en del av kursens krav på AI-medverkan

## Riktlinjer för framtida AI-agenter som bidrar till detta repo

- Följ befintlig kodstil (PEP 8, docstrings skrivna på svenska i detta projekt)
- Bibehåll de definierade exit-koderna i log_monitor.py (0-6) - ändra inte deras betydelse
- Verifiera manuellt att ändringar fungerar innan en PR öppnas
- Skriv tydliga commit-meddelanden på svenska, i linje med övriga commits i repot
- Dokumentera nya flaggor i README.md:s flaggförklaringstabell
