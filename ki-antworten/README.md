# KI-Antworten

Hier sammeln wir, was unsere KIs (Claude, ChatGPT, Codex …) zu Projektfragen antworten.
Die Seite **https://karstenuhlighh.github.io/capstone-betterbasket/** zeigt je Frage die Antworten von Karsten, Andi und Justus nebeneinander.

## Eine Antwort hinzufügen

Eine Datei pro Antwort in diesem Ordner anlegen, Name: `JJMMTT_Person_Thema.md`, z. B. `261218_Andi_Baseline.md`.

- **JJMMTT:** Datum der Antwort, so sortiert sich der Ordner von selbst chronologisch.
- **Person:** `Karsten`, `Andi`, `Justus` (oder z. B. `Maxi` für den Coach), groß geschrieben.
- **Thema:** kurz, Wörter mit Bindestrich, ohne Umlaute, z. B. `NOVA-Projekterweiterung`.
- PDFs und andere Anhänge folgen demselben Schema.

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
| `status` | `offen`, `übernommen` (die Gruppe folgt dieser Antwort) oder `verworfen` (bewusst nicht weiter verfolgt) |

Neue Frage? Erst auf der Seite nachsehen, ob es die `frage_id` schon gibt.

**Übersicht:** `uv run python scripts/ki_uebersicht.py` schreibt die Tabelle aller Antworten in `PROJEKTSTAND.md`. Nach neuen Dateien oder Statusänderungen einmal ausführen.
Ohne Git: auf github.com im Ordner `ki-antworten` auf **Add file → Create new file** klicken.

## Text zum Kopieren für Deine KI

> Formatiere Deine letzte Antwort als Markdown-Datei für unser Repo. Beginne mit diesem Kopf und fülle ihn aus:
> `---` / `frage_id: <kurze-id-mit-bindestrichen>` / `frage: <meine Frage im Wortlaut>` / `person: <karsten|andi|justus>` / `ki: <Dein Name>` / `thema: <Daten|Modell|Evaluation|App|Konzept|Präsentation|Sonstiges>` / `datum: <JJJJ-MM-TT>` / `status: offen` / `---`
> Darunter Deine Antwort unverändert. Dateiname: `JJMMTT_Person_Thema.md`.

Codex und Claude Code können die Datei direkt in `ki-antworten/` anlegen und committen.
