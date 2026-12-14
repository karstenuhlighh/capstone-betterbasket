---
frage_id: baseline
frage: Was nehmen wir als Baseline für den Recommender?
person: karsten
ki: Claude
thema: Evaluation
datum: 2026-12-14
status: offen
---

Jede Baseline an **zwei** Dingen messen: Verbessert sie das Ziel, und taugt sie als Ersatz? Sonst gewinnt immer „nimm das Produkt mit dem wenigsten Zucker“, auch wenn es Mineralwasser statt Joghurt ist.

| # | Baseline | Prüft |
|---|---|---|
| 1 | Zufälliges Produkt derselben Kategorie | Untergrenze |
| 2 | Meistgescanntes Produkt der Kategorie | „Was die Leute kaufen“ (nur wenn Scan-Daten reichen) |
| 3 | Produkt mit besserem Nutri-Score | Status quo |
| 4 | Nur Ziel, ohne Ähnlichkeit | Bringt der KNN-Schritt etwas? |
| 5 | Nur Ähnlichkeit, ohne Ziel | Bringt die Sortierung etwas? |

4 und 5 sind **Ablationen** (je einen Schritt abschalten).

**Kennzahlen:** Trefferquote (Ziel verbessert), mittlere Verbesserung, Ersatztauglichkeit (Ähnlichkeit / gleiche Unterkategorie), Kollateralschaden (anderer Wert deutlich schlechter).

**Empfehlung:** 1, 3, 4, 5. Optional ein kleiner Blindtest mit 20 Fällen: „würde ich als Ersatz kaufen?“
