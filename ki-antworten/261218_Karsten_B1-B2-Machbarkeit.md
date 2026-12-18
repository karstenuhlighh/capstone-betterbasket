---
frage_id: machbarkeit-b1-b2
frage: Taugen B1 (Kategorie vorhersagen) und B2 (Ballaststoffe schätzen) als überwachtes ML-Kernmodell?
person: karsten
ki: Claude
thema: Modell
datum: 2026-12-18
status: offen
---

Gerechnet am 18.12.2026, Notebook `eda/karsten_b1_b2_machbarkeit.ipynb`. Kurz: **B2 ist klar machbar und der stärkere Kandidat. B1 klappt für grobe Gruppen und taugt als Helfer.**

## Wie getestet

- **Daten:** `data/off_de.parquet`, nicht Justus' bereinigte Datei. Für B1 fehlen dort genau die Produkte ohne Kategorie, um die es geht. Für B2 sind dort 28.392 Ballaststoffwerte schon mit dem Gruppen-Median gefüllt, darauf darf man nicht trainieren.
- **Test:** 5-fache Kreuzvalidierung, **getrennt nach Marke** (`GroupKFold`, Maxis Hinweis). Kein Produkt einer Marke steht gleichzeitig in Training und Test.
- **Je Aufgabe:** Baselines, drei Algorithmen, Ablationen (Merkmale gezielt weglassen oder hinzufügen).

## B1 Kategorie vorhersagen

Ziel: Lebensmittelgruppe aus `food_groups_tags` (44 Klassen, grob 11). Eingabe: Produktname, als Variante Nährwerte und Zutaten. Kategorien sind tabu, aus ihnen ist das Ziel abgeleitet. Training: 145.406 Produkte.

| Modell | Trefferquote (44 Gruppen) | Trefferquote (11 Gruppen) |
|---|---|---|
| Baseline: häufigste Klasse | 8 % | 16 % |
| Baseline: erstes Wort des Namens | 56 % | 65 % |
| Naive Bayes, nur Name | 75 % | 82 % |
| Lineare SVM, nur Name | 79 % | 86 % |
| Logistisch (SGD), nur Name | 79 % | 86 % |
| **Lineare SVM, Name + Nährwerte** | **84 %** | **91 %** |

- **Nährwerte bringen rund 6 Prozentpunkte** (gemessen auf den 111.980 Produkten mit allen Nährwerten). Die Produkte ohne Gruppe haben alle Nährwerte, der Gewinn ist dort also nutzbar.
- **Zutaten** bringen weitere 7 Prozentpunkte, aber nur 24 % der Produkte ohne Gruppe haben welche.
- **Sicherheits-Schwelle 0,8:** 67 % der Testprodukte bekommen eine Gruppe, davon 94 % richtig. Auf die **77.587 Produkte ohne Gruppe mit Nährwerten** angewendet: 37.319 bekämen eine Gruppe. Diese Menge ist schwieriger als die Testdaten, eine Stichprobe von Hand steht aus.
- **Häufigste Fehler:** Fleisch gegen Wurst, Schokolade gegen Süßwaren.
- **Justus' 737 Vergleichsgruppen** (ein Testlauf): exakt bestenfalls 50 %, die richtige Gruppe unter den **Top 3 in 72 %**. Als einzige Gruppe für den Recommender reicht das nicht. Mit drei Vorschlägen (die App sucht in allen dreien oder lässt den Nutzer bestätigen) wird es brauchbar.

## B2 Ballaststoffe schätzen

Ziel: `fiber_100g`, nur echte Angaben (102.137 plausible Produkte). Eingabe: sieben Kern-Nährwerte, Lebensmittelgruppe (falls bekannt), **Energielücke**. Zu schätzen wären 88.067 Produkte mit Nährwerten, aber ohne Ballaststoffe.

| Modell | MAE | höchstens 1 g daneben |
|---|---|---|
| Baseline: Median gesamt | 2,87 g | 28 % |
| Baseline: Median grobe Gruppe | 2,48 g | 43 % |
| Baseline: Median feine Gruppe | 2,30 g | 47 % |
| Baseline: Median feinste Kategorie (Justus' Ansatz am nächsten) | 2,08 g | 52 % |
| Ridge-Regression (linear) | 2,33 g | 40 % |
| k-Nächste-Nachbarn (k=15) | 1,18 g | 70 % |
| **Gradient Boosting** | **1,19 g** | **73 %** |

- **Rund 43 % weniger Fehler als die beste Baseline.** Das lineare Modell schlägt die Baselines nicht: Der Zusammenhang ist nicht linear, genau da lohnt ML.
- **Energielücke:** angegebene Energie minus Energie aus Kohlenhydraten, Eiweiß und Fett. Nach EU-Recht zählen Ballaststoffe mit 2 kcal je g zur Energie, aber nicht zu den Kohlenhydraten. Sie trägt am meisten (ohne sie 1,72 g, die Gruppe allein bringt fast nichts). Kein Leakage, das Merkmal gibt es auch ohne Ballaststoff-Angabe. Aber offen erklären: Das Modell nutzt eine Kennzeichnungsregel, nicht nur Muster.
- **Ohne bekannte Gruppe** steigt der Fehler von 0,97 g auf 1,63 g. Die Hälfte der zu schätzenden Produkte hat keine Gruppe. Hier könnte B1 die Gruppe liefern (Kette B1 → B2, noch nicht getestet).
- **Verdächtige Nullen** (969, z. B. Brot mit 0 g) ändern das Ergebnis kaum.
- Justus' 1,57 g für den Gruppen-Median sind auf seinem Datensatz und ohne Trennung nach Marke gemessen, also nicht direkt vergleichbar.

### Helfen mehr Daten aus anderen Ländern?

Getestet nur auf deutschen Produkten, ausländische Produkte von Marken aus dem Test-Fold ausgeschlossen.

| Trainingsdaten | zusätzliche Produkte | MAE |
|---|---|---|
| **nur Deutschland** | – | **1,19 g** |
| + EU (ohne DE) | 581.023 | 1,30 g |
| + nur Frankreich | 325.972 | 1,29 g |
| + Welt ohne EU | 839.834 | 1,63 g |
| + nur USA/Kanada | 621.688 | 1,78 g |

- **Nein.** USA/Kanada schaden am meisten. Dort zählen Ballaststoffe zu den Kohlenhydraten, die Energielücke bedeutet also etwas anderes. Passt zur Vermutung, ist aber kein Beweis.
- Auch EU-Daten schaden leicht. Ein Merkmal „Herkunft Deutschland“ nutzt das Modell nicht. Deutsche Produkte stärker gewichten hilft etwas, erreicht „nur Deutschland“ aber nicht.
- Deutung (ungeprüft): Für B2 ist die Datenmenge nicht der Engpass. Prüfbar mit einer Lernkurve (25/50/100 % der deutschen Daten).
- Österreich/Schweiz allein ist nicht getestet.

## Nebenbefunde zu den Daten

- **Mehr deutsche Produkte im Rohexport:** Unser Filter „Land = Deutschland“ ist lückenhaft. Nimmt man Produkte aus Österreich/Schweiz und Produkte mit deutscher EAN (400 bis 440) dazu, wächst Justus' bereinigter Datensatz (seine Filterkette nachgespielt) von rund 93.000 auf rund 114.000 (AT/CH) bzw. 135.000 (+ deutsche EAN), also um bis zu 46 %. Haken: Deutsche EAN heißt nicht sicher „in Deutschland verkauft“ (z. B. Lidl-Produkte mit Packungen je Land).
- **„Zubereitet“-Werte fehlen bewusst:** Bei rund 1.000 Produkten (z. B. Nesquik, Instantsuppen) gibt es Nährwerte nur für das zubereitete Produkt. `build_off_de.py` liest nur „wie verkauft“. Das ist richtig so, beides zu mischen wäre nicht vergleichbar.
- **Zum Ziel „alle 418.810 Produkte“:** 223.840 Produkten fehlen Kernwerte. Davon haben 186.481 weder Zutaten noch ein Zutaten- oder Nährwertfoto. Über Bilderkennung und Schätzung erreichbar sind realistisch rund 37.000.

## Vorschlag (nicht entschieden)

- **B2 als ML-Kernmodell.** Erfüllt die Kursvorgabe (Baseline, drei Algorithmen, Kreuzvalidierung, Ablationen) und macht das Ziel „mehr Ballaststoffe“ für alle Produkte erst möglich. Auch der Nutri-Score braucht seit 2023 die Ballaststoffe.
- **B1 als Zulieferer:** Gruppe für B2 und Vorschlagsliste (Top 3) für den Recommender.

## Nächste Schritte

1. Kette B1 → B2: senkt die vorhergesagte Gruppe den Fehler bei Produkten ohne Gruppe?
2. Stichprobe von Hand für B1: 200 bis 300 Produkte aus der Vorhersagemenge, zu dritt etwa eine Stunde.
3. B2: Lernkurve, Hyperparameter tunen, eventuell AT/CH als Trainingsdaten testen.

Neu nötig für die Varianten mit Auslandsdaten: `uv run python scripts/build_world_fiber.py` (schreibt `data/raw/world_fiber.parquet`, nicht im Repo, braucht den Rohexport `data/raw/food.parquet`).
