---
frage_id: neue-value-proposition
frage: Wir laufen mit BetterBasket Gefahr, eher eine Datenanalyse als ein Data-Science-Projekt zu bauen. Welche andere Value Proposition auf Basis von Open Food Facts erlaubt echte Machine-Learning-Modelle mit spannendem Nutzen?
person: andi
ki: Claude
thema: Konzept
datum: 2026-12-18
status: offen
---

Zuerst ein Machbarkeits-Check auf `data/off_de.parquet`, weil er eine Idee aus dem Ordner einschränkt: **Nährwerte aus Zutaten schätzen** (Maxi, Idee 2) hilft weniger Produkten, als es dort klingt. Gemessen auf den 430.646 Produkten am 18.12.2026:

| Gruppe | Produkte |
|---|---|
| Zutatentext vorhanden | 120.291 (27,9 %) |
| Kernwerte komplett (Energie, Fett, Zucker, Eiweiß, Salz) | 196.317 (45,6 %) |
| Zutaten **und** Kernwerte | 100.537 |
| Zutaten, aber **ohne** Kernwerte | nur 19.754 (4,6 %) |
| Nur Name, weder Kernwerte noch Zutaten | 207.537 |
| Kategorie, aber ohne Kernwerte | 57.888 |
| Kernwerte komplett, aber **ohne Ballaststoffe** | 91.378 |
| NOVA vorhanden / davon ohne Kernwerte | 110.376 / 14.762 |

Die meisten Produkte ohne Nährwerte haben auch keine Zutaten. Ein Modell „aus Zutaten schätzen" würde nur etwa 20.000 Produkte vervollständigen. Mit Name und Kategorie wären es mehr, aber ungenauer. Die Zahlen sind mit meiner Definition von „vorhanden" gemessen (Zutatentext länger als 10 Zeichen, alle fünf Kernwerte nicht leer) und weichen deshalb von Maxis 29 %/55 % ab.

## Vorschläge für eine neue Value Proposition

Jeweils mit Zielvariable, Leakage-Check und Baseline.

### A. „NutriFill": Produktkarten vervollständigen

- **Value Proposition:** Betreiber von Ernährungs-Apps und Händler-Shops verlieren heute Reichweite, weil bei mehr als der Hälfte der Produkte Nährwerte, Ballaststoffe oder Verarbeitungsgrad fehlen. NutriFill schätzt aus Name, Kategorie und Zutaten die fehlenden Werte mit Unsicherheitsband und liefert dadurch mehr bewertbare Produkte.
- **ML:** Mehrziel-Regression (Ballaststoffe, Zucker, Fett, Eiweiß, Salz) plus Klassifikation (NOVA, Kategorie). Modelle: Ridge auf TF-IDF, Random Forest, Gradient Boosting, Embeddings. Baseline: Kategoriemittelwert. Kennzahl: MAE in Gramm, bei NOVA F1.
- **Leakage:** Kein Nutri-Score oder NOVA als Eingabe. Ballaststoffe nur mit offener Notiz zur Kalorienformel (wie bei Karsten B2).
- **Risiko:** Zutaten-Lücke wie oben, daher Name und Kategorie als Hauptsignal.

### B. „DataGuard": Fehler in Produktdaten finden

- **Value Proposition:** Open-Food-Facts-Beitragende und Händler verlieren Qualität, weil fehlerhafte Einträge (etwa Energie, die nicht zu den Makros passt) unentdeckt bleiben und Vergleiche verfälschen. DataGuard markiert verdächtige Einträge schon bei der Eingabe.
- **ML:** Erwartungswert je Produkt aus Kategorie und Zutaten schätzen, große Abweichung gilt als Anomalie. Modelle: Isolation Forest, Autoencoder, Regression mit Residuen. Messung über künstlich eingebaute Fehler (Werte vertauscht, Faktor 10) und die bekannten Regelverletzungen. Rund 3,9 % der Produkte mit Kernwerten und Kohlenhydraten (196.264) verletzen die Energie-Regel (±25 % gegen 4/4/9 kcal je g Eiweiß/Kohlenhydrate/Fett).
- **Stärke:** Evaluation ist sauber möglich, Nutzen sofort verständlich. **Schwäche:** Wahrheit nur künstlich.

### C. „ProcessScan": Verarbeitungsgrad aus der Nährwerttabelle

- **Value Proposition:** Verbraucher erkennen stark verarbeitete Produkte nicht, wenn nur die Tabelle vorliegt. ProcessScan schätzt die NOVA-Stufe mit Wahrscheinlichkeit und zeigt die Treiber (SHAP).
- **Achtung:** Inhaltlich schon Justus' NOVA-Erweiterung und Maxis Idee 1. Dann sollte C in A oder als Baustein von BetterBasket stecken, nicht als drittes Projekt daneben.

### D. „PreisKompass": Preis je kg schätzen (mit Open Prices)

- **Value Proposition:** Haushalte mit kleinem Budget haben keinen Überblick, welche Alternative günstiger ist. Das Modell schätzt den Preisbereich aus Kategorie, Marke, Bio, Packungsgröße und Nährwerten.
- **Daten:** Nach Karstens Zahlen nur 8.867 Produkte mit Preis (9,5 %), mehrere Länder und Jahre. Externer Datensatz, Lizenz prüfen. Stärkster Nutzen, aber höchstes Datenrisiko.

## Vergleich

| | Echtes ML | Evaluation möglich | Nutzen verständlich | Risiko | Neu gegenüber Ordner |
|---|---|---|---|---|---|
| A NutriFill | ja, mehrere Aufgaben | ja (Test auf vollständigen Produkten) | hoch | mittel (Lücken) | teilweise (Karsten B1, B2) |
| B DataGuard | ja (unüberwacht) | nur künstliche Fehler | mittel | mittel | ja |
| C ProcessScan | ja | ja | mittel | niedrig | nein (Justus) |
| D PreisKompass | ja | ja, kleine Daten | hoch | hoch | Karsten C1 |

## Vorschlag

A als Hauptprojekt, mit C als eines der Zielmodelle (das nimmt Justus' Arbeit mit) und B als Qualitätsprüfung davor. BetterBasket bleibt als Anwendung obendrauf: Die Empfehlung läuft dann auf den vervollständigten Daten, statt dass sie als Hauptsache verkauft wird.

Aussage für die Präsentation: „Wir machen aus unvollständigen Produktdaten bewertbare Produkte und zeigen mit BetterBasket, was das nützt."

## Offene Entscheidungen für die Gruppe

1. Soll Fortschritt in A an Name und Kategorie hängen (mehr Produkte, ungenauer) oder an den Zutaten (weniger, genauer)?
2. Bleibt BetterBasket als Name und Anwendung, oder bekommt das Projekt einen neuen?
3. Zählt für den Kurs „drei Algorithmen mit Kreuzvalidierung" (Karstens offene Frage fürs PM-Meeting)? A und B erfüllen das.
