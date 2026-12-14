---
frage_id: pipeline-review
frage: Passt unser Pipeline-Diagramm (Nutzerprofil, Clustering, KNN, Ranking, Top 5)?
person: karsten
ki: Claude
thema: Konzept
datum: 2026-12-14
status: offen
---

Aufbau schlüssig. Fünf Punkte vor dem Bauen:

1. **Clustering + KNN hintereinander ist doppelt.** Cluster schneiden Nachbarn am Rand ab. Vorschlag: „Passendes Produktcluster“ durch **Kategorie bzw. Anlass** ersetzen, Clustering in die EDA verschieben.
2. **Persönliche Angaben** (Alter, Geschlecht …) ändern beim Einzelprodukt die Reihenfolge nur bei **mehreren** Zielen. Begründen oder für den MVP streichen. Gewicht weglassen.
3. **Gewichtung im Score offenlegen**, sonst ist es dieselbe versteckte Formel, die wir am Nutri-Score kritisieren.
4. **Block Evaluation/Baseline fehlt** (Zufall, Nutri-Score, nur Ziel, nur Ähnlichkeit).
5. **Portionen bzw. je 100 kcal** für den Vergleich über Kategorien, und als Ergebnis auch **„Deine Wahl ist schon gut“**.

Offen: Gilt „mindestens drei Algorithmen mit Kreuzvalidierung“ aus `01_assignment.md` auch fürs Capstone? Im PM-Meeting 19.12. klären.
