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
```

## Arbeitspakete

| AP | Inhalt | Wer (Vorschlag) | Fertig, wenn … |
|---|---|---|---|
| **AP0 Entscheidungen** | Grundausrichtung (Entscheidung 0), was heißt "besser" (1), Kernwerte aus Zutaten streichen ja/nein, Sicherheits-Schwelle für vorhergesagte Werte, Filter vegan/Allergene (6) | alle, Montag früh | Einträge in "Getroffene Entscheidungen" |
| **AP1 Gemeinsame Basis** | Regeln für Trainingsmengen (echte Werte, Plausibilität), eine Aufteilung für alle Modelle (nach Marke, fester Seed), gleiches Ergebnisformat (Baseline, 3 Algorithmen, CV-Mittel ± Streuung, Testwert), Tag-Schema (`*_vorhergesagt`, `*_sicherheit`), Annahme-Schwellen | Justus | Modul oder Notebook-Abschnitt, den alle nutzen |
| **AP2 Kategorie (B1)** | Name + Nährwerte (+ Zutaten falls da), Ausgabe Top-3 mit kalibrierter Wahrscheinlichkeit, Schwelle festlegen, Stichprobe von 100 Produkten ohne Gruppe von Hand | Karsten | Testwert und Trefferquote der Stichprobe bekannt; Vorhersagedatei für Produkte ohne Kategorie |
| **AP3 Ballaststoffe (B2)** | Tuning, Lernkurve, Ursache für schlechtere Schätzung ohne Gruppe, Unsicherheitsband | Karsten | MAE auf Test, Vorhersagedatei für die rund 88.000 Produkte ohne Wert |
| **AP4 Nutri-Score per Formel** | offizielle Formel nachbauen, gegen den Open-Food-Facts-Score prüfen (Übereinstimmung der Note), Obst-/Gemüseanteil schätzen und Einfluss messen | Justus | Übereinstimmung in % bekannt; Score für Produkte mit vorhergesagter Kategorie |
| **AP5 NOVA (B3)** | Eingabe nur Nährwerte + Name (keine Zutaten, keine Zusatzstoffe), Baseline "immer 4", 3 Algorithmen, Makro-F1, Verwechslungsmatrix, Ablation (Nährwerte / + Name / + Kategorie); danach Kalibrierung und SHAP | Andi (Modell), Justus (Kalibrierung, SHAP) | Modell klar über Baseline; kalibrierte Wahrscheinlichkeiten; Vorhersagedatei für Produkte ohne NOVA |
| **AP6 Aufgefüllter Datensatz** | Vorhersagen aus AP2 bis AP5 mit Tags zusammenführen, Plausibilitätsregeln erneut anwenden, Abdeckung zählen | Justus | neue Parquet-Datei mit Tags; echte Zahl statt Schätzung "180.000 bis 190.000" |
| **AP7 Recommender** | Score aus Nutri-Score, NOVA-Wahrscheinlichkeit und Profil-Gewichten; Abschlag für vorhergesagte Werte; Filter vegan/Allergene als Regeln; Einbau in `betterbasket/recommend.py` | Karsten (Code), Justus (Score) | `recommend()` liefert Top-N mit Kennzeichnung "vorhergesagt" |
| **AP8 Zwischenvergleich** | Recommender gegen Baselines (Zufall, nur Nutri-Score, nur Ähnlichkeit) auf den Ersatzpaaren; Verbesserungsquote, Ähnlichkeit, Abdeckung, Kollateralschaden; Projektstand aktualisieren | alle, Freitag | Tabelle Baseline gegen ML; offene Punkte für Woche 3 |
| *optional* | Kernwerte aus Zutaten, Clustering/Health-Washing, Datenfehler (B7) | wer Luft hat | nur wenn AP2 bis AP7 im Plan liegen |

## Tagesplan (Tag 6 bis 10)

| Tag | Andi | Karsten | Justus |
|---|---|---|---|
| 6 | AP0; AP5 Halbtages-Check | AP0; AP2 Stichprobe | AP0; AP1 |
| 7 | AP5 Algorithmen, CV | AP2 abschließen | AP4 Formel und Prüfung |
| 8 | AP5 Ablation | AP3 | AP5 Kalibrierung, SHAP |
| 9 | (B7 optional) | AP7 Einbau | AP6 Zusammenführen; AP7 Score |
| 10 | AP8 | AP8 | AP8 |

## Kritischer Pfad und Risiken

- **Kritischer Pfad:** AP2 → AP4 → AP6 → AP7 → AP8. Verzögert sich die Kategorie, fehlen Nutri-Score und Datenzuwachs. Notlösung: AP7 läuft zuerst auf dem heutigen Datensatz (92.924 Produkte), das Auffüllen kommt nach.
- **NOVA schlägt die Baseline nicht deutlich:** Dann wird B2 (Ballaststoffe) das Kernmodell, wie Karsten vorschlägt. NOVA bleibt dann nur dort, wo Open Food Facts den Wert schon liefert.
- **Feiertage:** Tag 6 bis 10 fallen voraussichtlich auf den 21. bis 25.12. Fallen der 24. und 25. weg, schrumpft die Woche auf drei Tage. Dann AP4 und AP6 zusammenlegen und die optionalen Punkte streichen.
- **Abhängigkeit von Entscheidungen:** Ohne AP0 rechnet jeder an einer anderen Variante. AP0 auf eine Stunde am Montagmorgen festlegen.
