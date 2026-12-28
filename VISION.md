# VISION.md

## Vision

LogSiren ska vara ett enkelt och lättförståeligt verktyg som hjälper mindre system och nybörjare inom säkerhet att upptäcka ett av de vanligaste angreppsmönstren - brute-force-attacker mot inloggningar - utan att kräva en komplex och dyr SIEM-lösning.

## Problemet det löser

Många mindre system och servrar saknar övervakning av misslyckade inloggningsförsök, vilket gör dem sårbara för brute-force-attacker som kan pågå obemärkt under lång tid innan skadan upptäcks.

## Målgrupp

- Studenter som lär sig grunderna i loggövervakning och säkerhetsanalys
- Småföretag och privatpersoner utan budget för dyra SIEM-lösningar
- Alla som snabbt vill analysera en loggfil efter misstänkta inloggningsmönster

## Vägledande principer

- **Enkelhet före komplexitet** - ska gå att förstå och använda utan tung dokumentation
- **Inga externa beroenden** - körs med endast Pythons standardbibliotek
- **Tydliga felmeddelanden och förutsägbara exit-koder** - lätt att felsöka och integrera i andra verktyg
- **Lätt att bygga vidare på** - t.ex. nya detektionsregler eller nya loggformat

## Framtida riktning

Utanför kursens nuvarande scope, men naturliga nästa steg för projektet:

- Stöd för fler loggformat (t.ex. SSH auth.log, Apache/Nginx-access-loggar)
- Realtidsövervakning (liknande `tail -f`) istället för batch-analys av färdiga filer
- Notifiering via e-post eller Slack vid larm
- Konfigurerbara detektionsregler via en separat config-fil istället för enbart CLI-flaggor
