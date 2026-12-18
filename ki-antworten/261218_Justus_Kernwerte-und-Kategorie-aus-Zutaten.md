---
frage_id: kernwerte-kategorie-aus-zutaten
frage: Kann man die Kernwerte und die Kategorien anhand der Zutatenliste vorhersagen, wenn wir den "vollständigen" Datensatz als Trainingsdaten nehmen?
person: justus
ki: Claude
thema: Modell
datum: 2026-12-18
status: offen
---

Kurz: Ja, beides lässt sich vorhersagen, und schon ein einfaches Textmodell halbiert den Fehler. Der Haken ist die Zahl der Produkte, die davon profitieren würden.

## Wer würde profitieren? (Rohdaten, gleiche Filter wie im Notebook)

| Fall | Produkte |
|---|---|
| Zutaten vorhanden, Kernwerte unvollständig | **16.730** |
| – davon gar keine Kernwerte | 11.893 |
| – davon fehlen nur 1 bis 2 Werte | 4.046 |
| Kernwerte und Zutaten vorhanden, keine Kategorie | **6.659** |
| Kernwerte vorhanden, weder Kategorie noch Zutaten | 56.412 |
| nur Name, keine Kernwerte, keine Zutaten | 207.110 |

Andis Messung bestätigt sich: Aus Zutaten ließen sich nur etwa 17.000 Produkte vervollständigen. Die große Lücke sind die 207.000 Produkte, die nur einen Namen haben.

## Erste Machbarkeitsprüfung

Aufbau: Trainiert und getestet auf dem bereinigten Datensatz (`data/off_de_clean.parquet`), ohne die `ing_low_quality`-Produkte (70.362 Train, 15.175 Test). Train und Test sind **nach Marke getrennt**, damit keine Schwester-Sorten in beiden landen. Als Merkmale dienen Wörter und Buchstabenfolgen aus dem Zutatentext (TF-IDF). Gemessen am 18.12.2026.

**Kernwerte** (Ridge-Regression gegen "immer den Median raten", mittlerer Fehler je 100 g):

| Nährwert | Baseline | Modell | Verbesserung |
|---|---|---|---|
| Energie | 158 kcal | 80 kcal | 49 % |
| Zucker | 12,1 g | 5,7 g | 53 % |
| Eiweiß | 5,9 g | 2,9 g | 52 % |
| Fett | 12,0 g | 6,0 g | 50 % |
| Salz | 1,18 g | 0,76 g | 35 % |

**Kategorie:**
- Für die 737 Vergleichsgruppen trifft das Modell (logistische Regression) in 42 % der Fälle die richtige Gruppe an erster Stelle. In 73 % ist sie unter den ersten fünf. Die Baseline (häufigste Gruppe) liegt unter 1 %.
- Für die 11 groben Lebensmittelgruppen trifft es 87 %, die Baseline 21 %.

## Einschätzung

- **Das Signal ist klar da.** Für eine Anzeige taugen 80 kcal oder 6 g Fett Fehler aber noch nicht. Für eine grobe Einordnung ("eher fettreich") reicht es eher. Ehrlich wäre deshalb eine Vorhersage **mit Unsicherheitsband**.
- **Verbesserungspotenzial:** Ridge ist das einfachste Modell. Die Zutatenliste enthält zwei starke Hinweise, die TF-IDF ignoriert:
  - die **Reihenfolge**: Die erste Zutat ist die größte.
  - die **Prozentangaben**: "45 % Zucker".
  Daraus abgeleitete Merkmale, dazu Gradient Boosting oder mehrsprachige Embeddings, ergeben eine gute Modellvergleichs-Geschichte.
- **Kategorie ist der stärkere Use Case:** 87 % bei den groben Gruppen. Bei den feinen Gruppen ist ein Vorschlag "Top 5 zur Auswahl" realistisch. Kombiniert mit dem Produktnamen wird das voraussichtlich noch deutlich besser. Der Name ist bei fast allen Produkten vorhanden, damit wären auch die 56.412 Produkte ohne Zutaten erreichbar.
- **Vorsicht beim Übertragen:** Getestet wurde nur auf vollständigen Produkten. Die Produkte, die vervollständigt werden sollen, könnten anders sein. Bei Nesquik zum Beispiel gibt es nur Werte "zubereitet". Eine Stichprobe von Hand aus der Zielgruppe gehört deshalb dazu.

## Vorschlag

Kategorie aus **Name und Zutaten** als Kernmodell. Es erreicht die meisten Produkte und hat ein messbares Ziel. Die Nährwert-Regression wäre die zweite Aufgabe, mit Unsicherheitsband. Das entspricht Andis "NutriFill", mit belegten Zahlen.
