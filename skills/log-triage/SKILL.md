---
name: log-triage
description: Guides triage of a LogSiren alert report - explains what a brute-force alert means and proposes concrete next incident-response steps. Use after running log_monitor.py and getting one or more alerts.
---

## Arbetsflöde

1. Läs larmraden/-raderna (IP-adress, antal försök, tidsfönster, användarnamn som testats).
2. Bedöm allvarlighetsgrad utifrån:
   - Hur många försök inom hur kort tid (fler/snabbare = allvarligare)
   - Om försöken riktar sig mot ett generiskt konto (t.ex. "admin") eller ett specifikt användarkonto
   - Om IP-adressen är känd/intern eller extern/okänd
3. Föreslå konkreta nästa steg, t.ex.:
   - Blockera IP-adressen i brandväggen om den är extern och attacken pågår
   - Kontrollera om något inloggningsförsök lyckades (SUCCESS) från samma IP strax efter larmet - tecken på att attacken lyckades
   - Eskalera till ansvarig (t.ex. systemadministratör) om kontot som attackerats är känsligt
   - Dokumentera händelsen (tid, IP, konto, åtgärd) för uppföljning
4. Presentera svaret kort och tydligt, i stil med en incidentrapport - inte som en lång utläggning.
