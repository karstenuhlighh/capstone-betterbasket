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

### So berechnet B1 die Gruppe

1. **Trainingsdaten:** 111.980 deutsche Produkte, bei denen Gruppe, Name und alle Nährwerte bekannt sind. Die Gruppe ist die richtige Antwort, aus der das Modell lernt.
2. **Aus dem Namen werden Zahlen (TF-IDF):** Der Name wird in Wörter und in kurze Buchstabenfolgen zerlegt, aus „Haferflocken“ etwa „ha“, „haf“, „hafe“ usw. So erkennt das Modell auch „Hafer-Knusper“ oder Tippfehler. Jede Folge bekommt ein Gewicht: hoch, wenn sie selten und typisch ist („skyr“), niedrig, wenn sie überall vorkommt („bio“, „classic“).
3. **Nährwerte dazu:** Jeder der sieben Werte wird in 20 gleich große Bereiche geteilt (Quantile), etwa „Zucker sehr hoch“ oder „Fett niedrig“. Jeder Bereich wird ein Ja/Nein-Merkmal. So kann auch ein lineares Modell lernen, dass „viel Zucker“ zu Süßwaren passt.
4. **Das Modell lernt Gewichte:** Lineare SVM bzw. logistische Regression lernt für jede Gruppe, welche Merkmale dafür und welche dagegen sprechen. „skyr“ spricht für Milchprodukte, „Zucker sehr hoch“ für Süßwaren, „Salz hoch und Eiweiß hoch“ für Wurst.
5. **Vorhersage:** Für ein neues Produkt rechnet das Modell je Gruppe eine Punktzahl und nimmt die höchste. Die logistische Regression liefert zusätzlich eine Wahrscheinlichkeit (wie sicher sie ist), daraus kommen Sicherheits-Schwelle und Top 3.
6. **Test:** fünfmal trainieren und testen, jeweils auf Marken, die das Modell nie gesehen hat.

### Was B1 uns bringt

| Nutzen | Wie groß |
|---|---|
| **Mehr Produkte im Recommender:** 77.587 Produkte haben Nährwerte, aber keine Gruppe. Ohne Gruppe findet der Recommender keine Vergleichsprodukte. | Mit Sicherheit ab 0,8 bekommen 37.319 davon eine Gruppe. |
| **Vorschlagsliste für feine Gruppen:** Die App fragt „Skyr, Joghurt oder Quark?“ oder sucht in allen drei Gruppen. | richtige Gruppe in 72 % unter den Top 3 |
| **Zweites vollständiges Modell fürs Projekt:** Baseline, drei Algorithmen, Kreuzvalidierung nach Marke, Ablation | Nährwerte bringen +6 Prozentpunkte |
| Gruppe als Zulieferer für B2 | getestet, bringt nichts (siehe Kette B1 → B2) |

**Einordnung:** B1 ist ein Helfer, kein Kernmodell. Der Nutzen hängt daran, dass der Recommender mit groben Gruppen oder einer Vorschlagsliste arbeiten kann. Wie gut er dann empfiehlt, ist nicht getestet. Die 94 % bei hoher Sicherheit gelten für die Testdaten. Die Produkte ohne Gruppe sind schwerer (nur 48 % erreichen die Schwelle, im Test 67 %), dort zeigt erst die Stichprobe von Hand die echte Trefferquote.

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
- **Produkte ohne Gruppe** werden schlechter geschätzt (1,63 g gegen 0,97 g mit Gruppe). Das liegt aber kaum an der fehlenden Gruppe, siehe Kette B1 → B2 unten.
- **Verdächtige Nullen** (969, z. B. Brot mit 0 g) ändern das Ergebnis kaum.
- Justus' 1,57 g für den Gruppen-Median sind auf seinem Datensatz und ohne Trennung nach Marke gemessen, also nicht direkt vergleichbar.

### So schätzt das Modell die Ballaststoffe

**Kern: die Energielücke.** Auf jeder EU-Packung stehen Energie, Fett, Kohlenhydrate und Eiweiß. Die Umrechnung ist fest: Kohlenhydrate und Eiweiß 4 kcal je g, Fett 9 kcal je g, **Ballaststoffe 2 kcal je g**. Ballaststoffe zählen zur angegebenen Energie, aber nicht zu den Kohlenhydraten. Rechnet man die Energie aus Kohlenhydraten, Eiweiß und Fett nach, bleibt ein Rest, der zu einem guten Teil aus Ballaststoffen stammt.

Beispiel Haferflocken (typische Packungswerte je 100 g):

| | Wert | Energie |
|---|---|---|
| Kohlenhydrate | 58,7 g × 4 | 234,8 kcal |
| Eiweiß | 13,5 g × 4 | 54,0 kcal |
| Fett | 7,0 g × 9 | 63,0 kcal |
| Summe berechnet | | 351,8 kcal |
| angegeben | | 372 kcal |
| **Lücke** | | **20,2 kcal ÷ 2 ≈ 10 g Ballaststoffe** (auf der Packung: rund 10 g) |

**Warum es trotzdem ein Modell braucht:** Die Lücke ist verrauscht.
- Hersteller runden („7 g“ statt 6,8 g), schon das verschiebt die Lücke um mehrere kcal.
- Andere Stoffe haben eigene Energiewerte: Zuckeralkohole (zuckerfreie Bonbons), Alkohol, Fruchtsäuren.
- Manche Hersteller rechnen mit leicht anderen Faktoren.

Das Modell bekommt deshalb die Lücke **zusammen mit** allen sieben Nährwerten und der Lebensmittelgruppe und lernt aus 102.137 Produkten mit echter Angabe, wann die Lücke verlässlich ist. Etwa: „Lücke groß, viele Kohlenhydrate, Müsli: Lücke glauben.“ Oder: „Lücke groß, Süßwaren, kaum Kohlenhydrate: eher Zuckeralkohol, Lücke nicht glauben.“

**Die beiden besten Modelle:**
- **Gradient Boosting:** 400 kleine Entscheidungsbäume hintereinander. Ein Baum ist eine Kette von Ja/Nein-Fragen („Lücke über 15 kcal? Kohlenhydrate über 50 g?“), jeder neue Baum korrigiert die Fehler der vorherigen.
- **k-Nächste-Nachbarn:** sucht die 15 Produkte mit den ähnlichsten Nährwerten und nimmt deren durchschnittlichen Ballaststoffgehalt.

Ein lineares Modell schafft es nicht besser als der Kategorie-Median, weil die Zusammenhänge nicht geradlinig sind (siehe Zuckeralkohole).

**Satz für die Präsentation:** Das Modell entdeckt keinen geheimen Zusammenhang. Es nutzt eine Kennzeichnungsregel und lernt, wie verrauscht die Angaben in der Praxis sind. Das offen zu sagen, macht das Ergebnis glaubwürdiger.

### Kette B1 → B2: hilft die vorhergesagte Gruppe?

Getestet am 18.12. nachmittags, Skript `eda/karsten_kette_b1_b2.py`. B1 (Name + Nährwerte) wurde in jedem Durchgang nur auf Marken trainiert, die nicht im B2-Testteil vorkommen.

| Echter Fall: Testprodukte ohne Gruppe (34 %) | MAE ohne Gruppe | MAE alle |
|---|---|---|
| ohne Kette (Gruppe bleibt „unbekannt“) | **1,63 g** | 1,19 g |
| B1-Gruppe für alle ohne Gruppe | 1,65 g | 1,20 g |
| B1-Gruppe nur ab Sicherheit 0,6 | 1,64 g | 1,20 g |

| Simulation: Testprodukte mit Gruppe | MAE |
|---|---|
| echte Gruppe | 0,97 g |
| von B1 vorhergesagte Gruppe | 0,98 g |
| Gruppe versteckt | 1,08 g |

- **Die Kette bringt B2 nichts.** B1 ersetzt die Gruppe zwar fast perfekt (0,98 g gegen 0,97 g, B1 trifft hier 84 %), aber die Gruppe ist für B2 nur rund 0,1 g wert.
- **Korrektur einer früheren Annahme:** Den Unterschied zwischen Produkten mit und ohne Gruppe (0,97 g gegen 1,63 g) hatte ich der fehlenden Gruppe zugeschrieben. Nur etwa 0,1 g gehen darauf zurück. Der Rest liegt an den Produkten selbst, vermutlich andere Produkte oder schlechter gepflegte Einträge (nicht geprüft).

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

- **Mehr deutsche Produkte im Rohexport:** Unser Filter „Land = Deutschland“ ist lückenhaft. Nimmt man Produkte aus Österreich/Schweiz und Produkte mit deutscher EAN (400 bis 440) dazu, wächst Justus' bereinigter Datensatz (seine Filterkette nachgespielt) von rund 93.000 auf rund 114.000 (AT/CH) bzw. 135.000 (+ deutsche EAN), also um bis zu 46 % (Skript `eda/karsten_filterkette_at_ch.py`). Haken: Deutsche EAN heißt nicht sicher „in Deutschland verkauft“ (z. B. Lidl-Produkte mit Packungen je Land).
- **„Zubereitet“-Werte fehlen bewusst:** Bei rund 1.000 Produkten (z. B. Nesquik, Instantsuppen) gibt es Nährwerte nur für das zubereitete Produkt. `build_off_de.py` liest nur „wie verkauft“. Das ist richtig so, beides zu mischen wäre nicht vergleichbar.
- **Zum Ziel „alle 418.810 Produkte“:** 223.840 Produkten fehlen Kernwerte. Davon haben 186.481 weder Zutaten noch ein Zutaten- oder Nährwertfoto. Über Bilderkennung und Schätzung erreichbar sind realistisch rund 37.000.

## Vorschlag (nicht entschieden)

- **B2 als ML-Kernmodell.** Erfüllt die Kursvorgabe (Baseline, drei Algorithmen, Kreuzvalidierung, Ablationen) und macht das Ziel „mehr Ballaststoffe“ für alle Produkte erst möglich. Auch der Nutri-Score braucht seit 2023 die Ballaststoffe.
- **B1 als Helfer für den Recommender:** Vorschlagsliste (Top 3) für Produkte ohne Gruppe. Als Zulieferer für B2 lohnt B1 nicht (Kette getestet, kein Gewinn).

## Nächste Schritte

1. B2: prüfen, was Produkte ohne Gruppe schwerer macht (mehr Nullen, Tippfehler, verrauschtere Energielücke?).
2. Stichprobe von Hand für B1: 200 bis 300 Produkte aus der Vorhersagemenge, zu dritt etwa eine Stunde.
3. B2: Lernkurve, Hyperparameter tunen, eventuell AT/CH als Trainingsdaten testen.

Neu nötig für die Varianten mit Auslandsdaten: `uv run python scripts/build_world_fiber.py` (schreibt `data/raw/world_fiber.parquet`, nicht im Repo, braucht den Rohexport `data/raw/food.parquet`).
