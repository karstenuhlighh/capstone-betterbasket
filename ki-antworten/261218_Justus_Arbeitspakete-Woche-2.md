---
frage_id: arbeitspakete-woche-2
frage: Struktur und Arbeitspakete für die Ziele der zweiten Projektwoche (Modelle auf vollständigen Produkten trainieren, kalibrierte Vorhersagen für unvollständige Produkte, als vorhergesagt taggen, Datensätze zusammenführen, Recommender)
person: justus
ki: Claude
thema: Konzept
datum: 2026-12-18
status: offen
---

Grundlage: Teamplan "erst Datensatz per ML auffüllen, dann NOVA, dann Recommender" in der angepassten Fassung (`261218_Justus_Machbarkeit-Gesamtplan.md`), Karstens B1/B2-Prüfung (`261218_Karsten_B1-B2-Machbarkeit.md`) und die Aufteilung in `PROJEKTSTAND.md`. Die Zuteilung zu Personen ist ein Vorschlag.

**Zeitrahmen:** Über Weihnachten arbeitet niemand, das Bootcamp geht am **Montag, 4.1.2027** weiter. Woche 2 ist damit **Mo 4.1. bis Fr 8.1.2027** (Tag 6 bis 10), Woche 3 ist Mo 11.1. bis Fr 15.1.2027 (Tag 11 bis 15).

**Neu vor allen anderen Schritten:** Die Trainingsdaten werden um Produkte aus **Österreich und der Schweiz** erweitert (AP00). Dafür werden Download und Vorfilterung neu gemacht.

**Meilenstein am Ende von Woche 2 (laut Gantt):** Die ML-Pipeline steht und ist gegen die Baseline verglichen. Konkret:
- Drei Modelle (Kategorie, Ballaststoffe, NOVA) sind gemessen, jeweils mit Baseline, mindestens drei Algorithmen und Kreuzvalidierung nach Marke.
- Es gibt einen aufgefüllten Datensatz mit Kennzeichnung "gemessen/vorhergesagt".
- Der Recommender nutzt Nutri-Score und NOVA und ist gegen die Baselines aus Woche 1 verglichen.

## Ablauf je Modell

```
1. Trainingsmenge  = Produkte, bei denen Ziel und Eingaben ECHT vorhanden sind
2. Aufteilung      = Train / Test (nach Marke getrennt), Test bleibt bis zum Schluss unberührt
3. Im Train-Teil   = Baseline + 3 Algorithmen mit Kreuzvalidierung, Tuning, Kalibrierung
4. Test            = einmal am Ende messen → diese Zahl kommt in die Präsentation
5. Vorhersage      = für die unvollständigen Produkte, mit Wert + Sicherheit
6. Kennzeichnen    = "vorhergesagt" je Feld, echte Werte nie überschreiben
7. Zusammenführen  = vollständige + aufgefüllte Produkte, Plausibilitätsregeln erneut anwenden
```

### Worauf es ankommt

1. **"Vollständig" heißt je Modell etwas anderes, nicht der bereinigte Datensatz mit 92.924 Produkten.**
   - Im bereinigten Datensatz haben alle Produkte eine Zutatenliste. Die Produkte, die aufgefüllt werden sollen (56.412 nur mit Kernwerten), haben keine. Ein Modell, das nur auf Produkten mit Zutaten trainiert wurde, sieht im Training andere Produkte, als es später vorhersagen soll.
   - Dort sind außerdem 28.392 Ballaststoffwerte schon mit dem Gruppen-Median aufgefüllt. Auf denen darf nicht trainiert werden.
   - **Regel:** Trainingsmenge = alle Produkte aus den Rohdaten, bei denen Zielwert und Eingaben echt sind und die Plausibilitätsregeln erfüllen (wie bei Karstens B1/B2).
2. **Train/Test nach Marke trennen** (`GroupShuffleSplit`), sonst landen Schwester-Sorten in beiden Teilen und die Werte sind zu gut. Kreuzvalidierung für Modellwahl und Tuning nur im Train-Teil.
3. **"Kalibriert" heißt je Modelltyp etwas anderes.**
   - Kategorie und NOVA (Klassifikation): Wahrscheinlichkeiten müssen stimmen (sagt das Modell 0,8, sollen etwa 80 % stimmen). Prüfen mit Kalibrierungskurve und Brier-Score. Kalibrieren auf einem eigenen Teil des Trainings (z. B. `CalibratedClassifierCV`), nicht auf dem Test.
   - Ballaststoffe (Regression): Gegenstück ist ein Unsicherheitsband, z. B. "3,1 g (1,8 bis 4,6 g)" über Quantil-Regression.
4. **Ketten beachten.** Bekommt NOVA die Kategorie als Eingabe, trainiert es mit echten, sagt aber oft mit vorhergesagten Kategorien vorher. Entweder NOVA ohne Kategorie bauen oder den Effekt messen (wie Karsten bei B1 → B2: kein Gewinn).
5. **Der Test auf vollständigen Produkten überschätzt die Qualität bei unvollständigen.** Bei Karsten erreichen nur 48 % der Zielprodukte die Sicherheits-Schwelle, im Test 67 %. Deshalb je Modell eine **Stichprobe von etwa 100 Zielprodukten von Hand** prüfen.
6. **Taggen und zusammenführen.**
   - Je Feld zusätzlich `*_vorhergesagt` (ja/nein) und `*_sicherheit`.
   - Vorhersagen unter der Schwelle werden nicht eingetragen.
   - **Der zusammengeführte Datensatz ist nie wieder Trainingsdatei**, sonst lernt ein späteres Modell die Vorhersagen der früheren mit.
   - Danach Plausibilitätsregeln erneut anwenden und den Nutri-Score für neue Produkte per Formel berechnen.

## Struktur

```
Schritt 1: Daten auffüllen           Schritt 2: Modell        Schritt 3: Produkt
AP2 Kategorie (B1) ───┐
                      ├─► AP4 Nutri-Score ─┐
AP3 Ballaststoffe (B2)┘    (Formel)        ├─► AP6 Aufgefüllter ─► AP7 Recommender ─► AP8 Zwischen-
                                           │      Datensatz                              vergleich
AP5 NOVA (B3) ─────────────────────────────┘
        ▲
AP0 Entscheidungen, AP1 gemeinsame Basis (Trainingsmengen, Split, Tag-Schema, Schwellen)
        ▲
AP00 Datenbasis DE + AT + CH (Download, Vorfilterung, Bereinigung neu)
```

## AP00: Datenbasis um Österreich und Schweiz erweitern (vor allen anderen Schritten)

**Ziel:** Mehr Trainingsdaten. Nach Karstens Messung (`eda/karsten_filterkette_at_ch.py`, Filterkette aus `04_eda_justus.ipynb` nachgespielt) wächst der bereinigte Datensatz von rund 93.000 auf **rund 114.000 Produkte** mit Österreich und der Schweiz und auf rund 135.000, wenn zusätzlich Produkte mit deutscher EAN (400 bis 440) dazukommen.

**Schritte:**
1. Rohdatei `data/raw/food.parquet` neu von Hugging Face laden (mehrere GB, siehe `data/README.md`).
2. `scripts/build_off_de.py` erweitern: Filter `countries_tags` enthält `en:germany`, `en:austria` oder `en:switzerland`. Dazu eine Spalte für das Land (`land_de`, `land_at`, `land_ch`; ein Produkt kann mehrere haben). Ausgabe als neue Datei (z. B. `data/off_dach.parquet`), die alte `off_de.parquet` bleibt zum Vergleich.
3. Bereinigung aus `04_eda_justus.ipynb` auf die neue Datei anwenden (gleiche Filter, Alkohol, kJ-Korrektur, Auffüllen, Zutaten-Vokabular, Ernährungsform). Ergebnis z. B. `data/off_dach_clean.parquet`, Filtertrichter neu dokumentieren.
4. Zahlen prüfen: Zuwachs je Land, Anteil Produkte nur aus AT/CH, Abgleich mit Karstens rund 114.000.

**Worauf es ankommt:**
- **Getestet wird nur auf deutschen Produkten.** Die App ist für den deutschen Markt. Österreich und Schweiz kommen nur ins Training.
- **Je Modell prüfen, ob die Zusatzdaten helfen:** Training nur DE gegen DE + AT + CH, Test jeweils auf denselben deutschen Testprodukten. Karsten hat bei B2 gesehen, dass EU-Daten leicht schaden. Die Zusatzdaten bleiben nur in den Modellen, in denen sie messbar helfen.
- **Deutsche EAN (400 bis 440) in AP0 entscheiden:** Sie bringt die meisten Produkte, heißt aber nicht sicher "in Deutschland verkauft" (z. B. Lidl-Packungen je Land).
- **Sprache:** Schweizer Produkte haben oft französische oder italienische Namen. Das Ladeskript bevorzugt schon den deutschen Text. Für Text-Modelle (Name, Zutaten) trotzdem den Sprachanteil prüfen.
- **Vergleichsgruppen ändern sich:** Mit mehr Produkten entstehen andere `category_group`-Gruppen als die heutigen 737. Alles, was auf den Gruppen aufbaut (Recommender, B1 auf feinen Gruppen), nutzt danach die neuen Gruppen.

**Fertig, wenn:** `data/off_dach_clean.parquet` liegt auf `main`, mit Länder-Spalten und dokumentiertem Filtertrichter. Alle Modelle in Woche 2 nutzen diese Datei bzw. die neue Rohdatei als Grundlage.

**Wer (Vorschlag):** Karsten (Download, Ladeskript, er hat die Filterkette schon), Justus (Bereinigung neu laufen lassen, Doku).

## Arbeitspakete

| AP | Inhalt | Wer (Vorschlag) | Fertig, wenn … |
|---|---|---|---|
| **AP00 Datenbasis DE + AT + CH** | Download und Vorfilterung neu, Bereinigung neu, Länder-Spalten (Details oben) | Karsten, Justus | `data/off_dach_clean.parquet` auf `main` |
| **AP0 Entscheidungen** | Grundausrichtung (Entscheidung 0), was heißt "besser" (1), Kernwerte aus Zutaten streichen ja/nein, Sicherheits-Schwelle für vorhergesagte Werte, Filter vegan/Allergene (6), deutsche EAN mit aufnehmen ja/nein | alle, Mo 4.1. früh | Einträge in "Getroffene Entscheidungen" |
| **AP1 Gemeinsame Basis** | Regeln für Trainingsmengen (echte Werte, Plausibilität), eine Aufteilung für alle Modelle (nach Marke, fester Seed), gleiches Ergebnisformat (Baseline, 3 Algorithmen, CV-Mittel ± Streuung, Testwert), Tag-Schema (`*_vorhergesagt`, `*_sicherheit`), Annahme-Schwellen | Justus | Modul oder Notebook-Abschnitt, den alle nutzen |
| **AP2 Kategorie (B1)** | Name + Nährwerte (+ Zutaten falls da), Ausgabe Top-3 mit kalibrierter Wahrscheinlichkeit, Schwelle festlegen, Stichprobe von 100 Produkten ohne Gruppe von Hand | Karsten | Testwert und Trefferquote der Stichprobe bekannt; Vorhersagedatei für Produkte ohne Kategorie |
| **AP3 Ballaststoffe (B2)** | Tuning, Lernkurve, Ursache für schlechtere Schätzung ohne Gruppe, Unsicherheitsband | Karsten | MAE auf Test, Vorhersagedatei für die rund 88.000 Produkte ohne Wert |
| **AP4 Nutri-Score per Formel** | offizielle Formel nachbauen, gegen den Open-Food-Facts-Score prüfen (Übereinstimmung der Note), Obst-/Gemüseanteil schätzen und Einfluss messen | Justus | Übereinstimmung in % bekannt; Score für Produkte mit vorhergesagter Kategorie |
| **AP5 NOVA (B3)** | Eingabe nur Nährwerte + Name (keine Zutaten, keine Zusatzstoffe), Baseline "immer 4", 3 Algorithmen, Makro-F1, Verwechslungsmatrix, Ablation (Nährwerte / + Name / + Kategorie); danach Kalibrierung und SHAP | Andi (Modell), Justus (Kalibrierung, SHAP) | Modell klar über Baseline; kalibrierte Wahrscheinlichkeiten; Vorhersagedatei für Produkte ohne NOVA |
| **AP6 Aufgefüllter Datensatz** | Vorhersagen aus AP2 bis AP5 mit Tags zusammenführen, Plausibilitätsregeln erneut anwenden, Abdeckung zählen | Justus | neue Parquet-Datei mit Tags; echte Zahl statt Schätzung "180.000 bis 190.000" |
| **AP7 Recommender** | Score aus Nutri-Score, NOVA-Wahrscheinlichkeit und Profil-Gewichten; Abschlag für vorhergesagte Werte; Filter vegan/Allergene als Regeln; Einbau in `betterbasket/recommend.py` | Karsten (Code), Justus (Score) | `recommend()` liefert Top-N mit Kennzeichnung "vorhergesagt" |
| **AP8 Zwischenvergleich** | Recommender gegen Baselines (Zufall, nur Nutri-Score, nur Ähnlichkeit) auf den Ersatzpaaren; Verbesserungsquote, Ähnlichkeit, Abdeckung, Kollateralschaden; Projektstand aktualisieren | alle, Freitag | Tabelle Baseline gegen ML; offene Punkte für Woche 3 |
| *optional* | Kernwerte aus Zutaten, Clustering/Health-Washing, Datenfehler (B7) | wer Luft hat | nur wenn AP2 bis AP7 im Plan liegen |

## Tagesplan Woche 2 (Mo 4.1. bis Fr 8.1.2027)

| Tag | Andi | Karsten | Justus |
|---|---|---|---|
| Tag 6, Mo 4.1. | AP0; AP5 Halbtages-Check (noch auf `off_de.parquet`, Code später neu laufen lassen) | AP0; **AP00** Download, Ladeskript DE + AT + CH | AP0; **AP00** Bereinigung auf neuer Datei; AP1 |
| Tag 7, Di 5.1. | AP5 Algorithmen, CV (auf neuer Datenbasis) | AP2 Modell, DE gegen DE + AT + CH | AP1 abschließen; AP4 Formel |
| Tag 8, Mi 6.1. | AP5 Ablation | AP2 Stichprobe von Hand; AP3 | AP4 Prüfung gegen OFF-Score; AP5 Kalibrierung, SHAP |
| Tag 9, Do 7.1. | AP5 Vorhersagedatei; (B7 optional) | AP3 abschließen; AP7 Einbau | AP6 Zusammenführen; AP7 Score |
| Tag 10, Fr 8.1. | AP8 | AP8 | AP8 |

Woche 3 (Mo 11.1. bis Fr 15.1.2027) bleibt laut Gantt für App, finale Evaluation, Tests und Präsentation. Was in Woche 2 nicht fertig wird, geht vom Puffer am Ende von Woche 3 ab.

## Kritischer Pfad und Risiken

- **Kritischer Pfad:** AP00 → AP2 → AP4 → AP6 → AP7 → AP8. Verzögert sich die Kategorie, fehlen Nutri-Score und Datenzuwachs. Notlösung: AP7 läuft zuerst auf dem heutigen Datensatz (92.924 Produkte), das Auffüllen kommt nach.
- **AP00 dauert länger als einen Tag** (Download mehrerer GB, Bereinigung neu): Dann starten die Modelle auf `off_de.parquet` und werden neu trainiert, sobald die neue Datei da ist. Code und Ablauf bleiben gleich, nur die Eingabedatei wechselt. Darum AP1 (gemeinsame Basis) so bauen, dass die Datei ein Parameter ist.
- **Zusatzdaten helfen nicht:** Bei B2 haben EU-Daten leicht geschadet. Je Modell gilt deshalb die Messung "nur DE gegen DE + AT + CH". Hilft es nicht, bleibt das Modell bei DE.
- **Nach der Pause:** Zwei Wochen ohne Arbeit. Vor der Pause den Stand sichern: alles committen, offene Entscheidungen für AP0 in `PROJEKTSTAND.md` sammeln, damit der Montag mit AP0 und AP00 sofort startet.
- **NOVA schlägt die Baseline nicht deutlich:** Dann wird B2 (Ballaststoffe) das Kernmodell, wie Karsten vorschlägt. NOVA bleibt dann nur dort, wo Open Food Facts den Wert schon liefert.
- **Abhängigkeit von Entscheidungen:** Ohne AP0 rechnet jeder an einer anderen Variante. AP0 auf eine Stunde am Montagmorgen festlegen.
