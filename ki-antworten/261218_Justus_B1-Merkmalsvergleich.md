---
frage_id: b1-merkmalsvergleich
frage: Wie gut lässt sich die Kategorie aus Produktname, Zutaten und Nährwerten vorhersagen, jeweils einzeln und kombiniert?
person: justus
ki: Claude
thema: Modell
datum: 2026-12-18
status: offen
---

Ergänzung zu Karstens B1-Prüfung (`261218_Karsten_B1-B2-Machbarkeit.md`). Karsten hat Name und Nährwerte mit Kreuzvalidierung auf den Rohdaten getestet. Hier kommt der Vergleich aller drei Quellen hinzu, inklusive **Zutaten allein** und **Name + Zutaten**, für unsere 737 Vergleichsgruppen und die 11 groben Lebensmittelgruppen.

**Kurz: Name und Zutaten sind etwa gleich stark und ergänzen sich gut. Zusammen liegt die richtige Vergleichsgruppe in 80 % der Fälle unter den Top 5.**

## Wie getestet

- **Daten:** `data/off_de_clean.parquet` ohne `ing_low_quality`-Produkte, damit alle drei Quellen bei jedem Produkt vorhanden sind (85.537 Produkte).
- **Aufteilung:** einmal 80/20, **getrennt nach Marke** (70.362 Train, 15.175 Test). Keine Kreuzvalidierung, also ein einziger Testlauf.
- **Merkmale:**
  - Name und Zutaten: Wörter und Wortpaare sowie Buchstabenfolgen (3 bis 5 Zeichen), TF-IDF.
  - Nährwerte: 8 Werte, logarithmiert, je in 20 Quantil-Stufen (Ja/Nein-Merkmale) plus skaliert.
- **Modell:** logistische Regression (SGD), nicht abgestimmt.
- **Ziele:** `category_group` (737 Gruppen) und die oberste Ebene von `food_groups_tags` (11 Gruppen; 9,5 % der Produkte haben keine und fehlen in diesem Test).

## Ergebnis (Angaben in Prozent)

| Merkmale | 737 Gruppen: Top-1 | Top-5 | Makro-F1 | 11 Gruppen: Treffer | Makro-F1 |
|---|---|---|---|---|---|
| Baseline (häufigste Gruppe) | 0,9 | – | – | 20,9 | – |
| nur Name | 44,5 | 70,9 | 40,8 | 82,1 | 70,5 |
| nur Zutaten | 42,0 | 73,0 | 35,9 | 86,5 | 73,6 |
| nur Nährwerte | 25,2 | 49,6 | 18,7 | 75,2 | 59,9 |
| **Name + Zutaten** | **50,1** | **80,3** | **45,1** | 90,2 | 77,1 |
| Name + Nährwerte | 45,0 | 68,6 | 41,0 | 89,3 | 75,3 |
| Zutaten + Nährwerte | 41,4 | 67,1 | 35,7 | 88,7 | 75,5 |
| alle drei | 50,0 | 74,4 | 45,1 | **91,1** | **77,6** |

## Was die Zahlen zeigen

- **Name und Zutaten sind etwa gleich stark** und ergänzen sich: zusammen 80 % Top-5 bei 737 Gruppen, einzeln 71 bis 73 %.
- **Nur der Name reicht für 71 % Top-5.** Das ist wichtig für die Produkte ohne Zutatenliste (56.412 Produkte haben Kernwerte, aber weder Kategorie noch Zutaten).
- **Nährwerte allein** sind schwächer, liegen aber weit über der Baseline (11 Gruppen: 75 %).
- **Makro-F1 liegt deutlich unter der Trefferquote:** Kleine Gruppen werden schlechter erkannt, etwa Babynahrung.

## Abgleich mit Karstens Ergebnis

- Bei den 11 Gruppen kommen beide Tests auf ähnliche Werte: Karsten 91 % (Name + Nährwerte, lineare SVM), hier 89 bis 91 %.
- Bei Karsten bringen die Nährwerte **+6 Prozentpunkte**. Hier verschlechtern sie bei 737 Gruppen sogar die Top-5 (80 auf 74 %), wenn sie zu Name und Zutaten kommen. Das spricht für ein **Modellproblem in diesem Test und keinen Datenbefund**: Ein ungetuntes lineares Modell mischt zehntausende Text-Merkmale mit wenigen Zahlen-Merkmalen schlecht. Karstens Wert ist mit Kreuzvalidierung gemessen und damit belastbarer.
- Karstens Top-3 bei 737 Gruppen (72 %) passt zu den Top-5-Werten hier.

## Grenzen

- Ein einziger Testlauf: Unterschiede von 1 bis 2 Prozentpunkten zwischen Varianten sind nicht belastbar.
- Getestet nur auf vollständigen Produkten. Die Produkte ohne Kategorie sind voraussichtlich schwerer (Karsten: nur 48 % erreichen dort seine Sicherheits-Schwelle, im Test 67 %).

## Vorschlag für den nächsten Schritt

- **Name + Zutaten als Textmodell**, die Nährwerte über ein zweites Modell dazu (zum Beispiel Gradient Boosting auf Nährwerten plus den Wahrscheinlichkeiten des Textmodells), statt alles in ein lineares Modell zu werfen.
- Mit Kreuzvalidierung nach Marke wie bei Karsten messen, damit die Zahlen vergleichbar sind.
- Für Produkte ohne Zutaten automatisch auf das Name-Modell (bzw. Name + Nährwerte) zurückfallen.
