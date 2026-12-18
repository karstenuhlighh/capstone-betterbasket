---
frage_id: naechster-schritt-recommender
frage: Wie wäre der nächste Schritt für ein Recommendation System?
person: justus
ki: Claude
thema: Modell
datum: 2026-12-17
status: offen
---

Erst klären, was „besser“ heißt, dann in vier Schritten vorgehen. Ausgangspunkt ist der bereinigte Datensatz `data/off_de_clean.parquet` (92.924 Produkte, 737 Vergleichsgruppen).

**1. Ziel und Auswertung festlegen**
- Es gibt keine Klicks oder Bewertungen, also brauchen wir Ersatzmaße.
- Eine Empfehlung muss **ähnlich** sein (gleiche Gruppe, ähnliche Nährwerte und Zutaten) und **besser** (niedrigerer `nova_group` oder besserer Nutri-Score).
- Ersatzmaße: Anteil Empfehlungen in derselben Gruppe, Abstand der Nährwerte, Verbesserung bei Nutri-Score/NOVA. Dazu eine kleine Handprüfung („würde ich das statt des Originals kaufen?“).

**2. Baseline**
- Produkt in seiner `category_group` suchen und die mit dem besten Nutri-Score oder NOVA ausgeben, ohne Ähnlichkeit. Das ist die Untergrenze, die jedes Modell schlagen muss.

**3. Ähnlichkeitsmodell innerhalb der Gruppe**
- Merkmale: acht Nährwerte (`log1p` bei Fett, gesättigten Fetten, Zucker, Ballaststoffen, Eiweiß, Salz, dann `StandardScaler`, nur auf den Trainingsdaten), dazu Zutaten aus `ingredients_vocab` mit kleinerem Gewicht.
- Verfahren: K-nächste-Nachbarn in der Gruppe, danach nach „besser“ filtern. Clustering als zweiter Ansatz zum Vergleich.
- Sonderfälle: `ing_low_quality` nur über Nährwerte, `group_fallback` (351) keine oder nur vorsichtige Empfehlung, `energy_suspect` ausschließen.

**4. Vergleichen und iterieren**
- Baseline, KNN und Clustering auf denselben Ersatzmaßen vergleichen, dann Fehler ansehen (z. B. `en:beverages` mischt Pulver und Fertiggetränke).
- Stellschrauben: Gewicht der Zutaten, Anzahl Nachbarn, Skalierung global oder pro Gruppe.

**Offene Fragen**
- Was genau ist „besser“: Nutri-Score (8,4 % fehlen), NOVA (7,5 % fehlen) oder eine eigene Kombination aus Zucker, Salz, gesättigten Fetten und Verarbeitung?
- Welche Frage steht dahinter („weniger Zucker“ oder „weniger verarbeitet“)? Davon hängt ab, welche Merkmale mehr zählen.
