---
name: commit-message
description: Writes a Conventional Commits-style commit message in Swedish from the staged git diff. Use when a commit message is needed for staged changes in this repo.
---

## Arbetsflöde

1. Kör `git diff --staged` och läs igenom ändringarna.
2. Föreslå ett meddelande i formatet: `<typ>: <kort beskrivning på svenska>`, där typ är en av: feat, fix, docs, test, refactor, chore (enligt Conventional Commits).
3. Håll första raden under 72 tecken. Lägg bara till en förklarande text under om anledningen till ändringen inte är uppenbar.
4. Visa meddelandet och vänta på godkännande innan någon commit skapas.
