# KI-Antworten

Hier sammeln wir, was unsere KIs (Claude, ChatGPT, Codex …) zu Projektfragen antworten.
Die Seite **https://karstenuhlighh.github.io/capstone-betterbasket/** zeigt je Frage die Antworten von Karsten, Andi und Justus nebeneinander.

## Eine Antwort hinzufügen

Eine Datei pro Antwort in diesem Ordner anlegen, Name: `<frage-id>__<person>.md`, z. B. `baseline__andi.md`.

```markdown
---
frage_id: baseline
frage: Was nehmen wir als Baseline für den Recommender?
person: andi
ki: ChatGPT
thema: Modell
datum: 2026-12-15
status: offen
---

Hier die Antwort der KI (Markdown, gerne unverändert einfügen).
```

**Felder**

| Feld | Werte |
|---|---|
| `frage_id` | kurz, klein, mit Bindestrichen. **Gleiche Frage = gleiche ID**, sonst landen die Antworten nicht nebeneinander |
| `frage` | die Frage im Wortlaut |
| `person` | `karsten`, `andi` oder `justus` |
| `ki` | z. B. `Claude`, `ChatGPT`, `Codex` |
| `thema` | `Daten`, `Modell`, `Evaluation`, `App`, `Konzept`, `Präsentation`, `Sonstiges` |
| `datum` | `JJJJ-MM-TT` |
| `status` | `offen` oder `übernommen` (die Gruppe hat sich für diese Antwort entschieden) |

Neue Frage? Erst auf der Seite nachsehen, ob es die `frage_id` schon gibt.
Ohne Git: auf github.com im Ordner `ki-antworten` auf **Add file → Create new file** klicken.

## Text zum Kopieren für Deine KI

> Formatiere Deine letzte Antwort als Markdown-Datei für unser Repo. Beginne mit diesem Kopf und fülle ihn aus:
> `---` / `frage_id: <kurze-id-mit-bindestrichen>` / `frage: <meine Frage im Wortlaut>` / `person: <karsten|andi|justus>` / `ki: <Dein Name>` / `thema: <Daten|Modell|Evaluation|App|Konzept|Präsentation|Sonstiges>` / `datum: <JJJJ-MM-TT>` / `status: offen` / `---`
> Darunter Deine Antwort unverändert. Dateiname: `<frage_id>__<person>.md`.

Codex und Claude Code können die Datei direkt in `ki-antworten/` anlegen und committen.
