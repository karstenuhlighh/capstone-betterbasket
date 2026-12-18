# BetterBasket: Wo wir stehen

Stand: Freitag, 18.12.2026, Tag 5 von 15 laut Zeitplan (Ende Woche 1)

## So pflegen wir diese Datei

- **Automatisch:** Die Tabelle „KI-Antworten“ erzeugt `uv run python scripts/ki_uebersicht.py` aus den Dateiköpfen in `ki-antworten/`. Nach neuen Antworten oder Statusänderungen einmal ausführen, nicht von Hand ändern.
- **Von Hand:** alles andere. Entscheidungen mit Datum eintragen, erledigte Punkte abhaken, Stand-Datum oben anpassen.
- **Status einer Antwort** im Dateikopf pflegen: `offen`, `übernommen` oder `verworfen`.

## Kurzfassung

- **Der Coach (Maxi) sieht ein ML-Kernmodell als Pflicht:** Der Recommender allein „rutscht zurück ins Filtern“. Empfohlen: NOVA aus Nährwerten und Produktname oder Nährwerte aus Zutaten als Kernmodell, Recommender oder Clustering als Produktschicht.
- **Zwei Vorschläge, wie das aussieht:** Justus macht das NOVA-Modell zum „besser“-Teil des Recommenders (Ziel, Erklärung, Auswertung). Andi schlägt vor, das Projekt umzudrehen: „NutriFill“ vervollständigt fehlende Produktdaten per ML, BetterBasket läuft als Anwendung obendrauf.
- **Woche 1 ist erledigt:** Daten, EDA, Kennzahlen, Baselines und ein laufender Prototyp.
- **Justus' Bereinigung ist auf `main`** (Pull Request #1, 17.12.). Andis EDA liegt noch auf dem Branch `eda-andi`. Karstens Prototyp-Erweiterung (alle Lebensmittel, neue Suche) liegt noch lokal.

## Wer macht was

| Person | Aufgabe | Stand |
|---|---|---|
| Andi | B3 Verarbeitungsgrad (NOVA) aus Nährwerten und B7 Datenfehler finden: Machbarkeit prüfen | 18.12. vormittags |
| Karsten | B1 Kategorie vorhersagen und B2 Ballaststoffe schätzen: Machbarkeit prüfen | geprüft 18.12., Ergebnis unten |
| Justus | Kalibrierung und SHAP für das NOVA-Modell | Vorschlag, Justus ist am 18.12. vormittags nicht da |

Bezeichnungen B1 bis B7 siehe `ki-antworten/261217_Karsten_ML-Use-Cases.md`.

## Zwischenstand B1 und B2 (Karsten, 18.12.)

Notebook: `eda/karsten_b1_b2_machbarkeit.ipynb`. Datenbasis `data/off_de.parquet` (nicht Justus' Datei: Für B1 fehlen dort die Produkte ohne Kategorie, für B2 sind Ballaststoffe teils schon mit dem Median gefüllt). 5-fache Kreuzvalidierung, getrennt nach Marke.

**B1 Kategorie: machbar für grobe Gruppen, als Helfer nützlich.**

| | Ergebnis |
|---|---|
| 44 Lebensmittelgruppen, nur Name | 79 % richtig (Baseline „erstes Wort“: 56 %) |
| 44 Gruppen, Name + Nährwerte | 84 % (nach 11 groben Gruppen: 91 %) |
| Justus' 737 Vergleichsgruppen (ein Testlauf) | exakt 50 %, richtige Gruppe unter den Top 3: 72 % |
| 77.587 Produkte ohne Gruppe, mit Nährwerten | 37.319 bekämen eine Gruppe (Sicherheit ab 0,8, im Test 94 % richtig; Stichprobe von Hand steht aus) |

**B2 Ballaststoffe: klar machbar, stärkerer Kandidat.**

| | Fehler (MAE) |
|---|---|
| Beste Baseline (Median der feinsten Kategorie) | 2,08 g |
| Lineares Modell | 2,33 g |
| Gradient Boosting / k-Nächste-Nachbarn | 1,19 g (rund 43 % weniger) |

- Größter Beitrag: die Energielücke (EU-Regel: Ballaststoffe zählen mit 2 kcal je g zur Energie, nicht zu den Kohlenhydraten). Ohne sie 1,72 g. In der Präsentation offen erklären.
- Produkte ohne Gruppe werden schlechter geschätzt (1,63 g gegen 0,97 g). **Kette B1 → B2 getestet: kein Gewinn** (1,65 g mit B1-Gruppe). B1 ersetzt die Gruppe zwar fast perfekt, aber die Gruppe ist für B2 nur rund 0,1 g wert. Der Rest liegt an den Produkten selbst (Ursache nicht geprüft).
- Mehr Daten helfen B2 nicht: mit EU-Daten 1,30 g, mit Daten aus USA/Kanada 1,78 g (dort zählen Ballaststoffe zu den Kohlenhydraten).

**Vorschlag (nicht entschieden):** B2 als ML-Kernmodell, B1 als Helfer für den Recommender (Vorschlagsliste mit drei Gruppen), nicht als Zulieferer für B2. Nächste Schritte: prüfen, was Produkte ohne Gruppe für B2 schwerer macht, Stichprobe von Hand für B1, Lernkurve und Tuning für B2.

## Vorschlag Justus: angepasster Gesamtplan (18.12.)

Quelle: `ki-antworten/261218_Justus_Machbarkeit-Gesamtplan.md`. Antwort auf den Teamplan „erst Datensatz per ML auffüllen, dann NOVA, dann Recommender“. Noch nicht entschieden.

**Kern:** Machbar, aber anders als geplant. Kernwerte und Ballaststoffe aus der Zutatenliste helfen wenig, weil die Zutaten gerade bei den Produkten fehlen, die man gewinnen will. NOVA aus Zutaten wäre ein Zirkelschluss (Open Food Facts berechnet NOVA per Regel aus den Zutaten).

| Schritt | Modell | Eingabe | Wer profitiert |
|---|---|---|---|
| 1a | Kategorie | Name (+ Nährwerte, + Zutaten falls da) | rund 63.000 Produkte ohne Kategorie |
| 1b | Nutri-Score | Formel auf Kategorie und Nährwerten (kein ML) | dieselben Produkte |
| 1c | Ballaststoffe | Nährwerte, Energielücke, Kategorie (Karstens Modell) | rund 88.000 ohne Wert |
| 2 | NOVA | Nährwerte und Name, ohne Zutaten und Zusatzstoffe | rund 91.000 ohne Zutaten |
| 3 | Recommender | Nutri-Score, NOVA, Präferenzen, Kennzeichnung „gemessen/geschätzt“ | |

- **Wichtigster Befund:** Ohne Kategorie gibt es keinen Nutri-Score. Die Kategorie-Vorhersage macht damit rund 63.000 Produkte bewertbar. Der Obst- und Gemüseanteil für die Formel muss zusätzlich geschätzt werden.
- **Kernwerte aus Zutaten:** nur 16.730 Produkte profitieren, Fehler groß (80 kcal, 6 g Fett). Streichen oder Nebenexperiment.
- **Regeln:** Nie auf geschätzten Werten trainieren. Vegan und Allergene über Regeln, unbekannt gilt nicht als erlaubt.
- **Erwartung:** Recommender wächst von rund 93.000 auf grob 180.000 bis 190.000 Produkte (Schätzung, nicht durchgerechnet).
- **Zeitrisiko:** Wird es knapp, fallen die Kernwerte aus Zutaten als Erstes weg.

## Getroffene Entscheidungen

| Datum | Entscheidung | Wer |
|---|---|---|
| 17.12.2026 | Justus' Bereinigung (`data/off_de_clean.parquet`, 737 Vergleichsgruppen) ist gemeinsame Datenbasis auf `main` | Justus (Pull Request #1) |
| 18.12.2026 | `ki-antworten/` einheitlich benannt (`JJMMTT_Person_Thema`), Status `verworfen` ergänzt, Übersicht per Skript | Karsten |

Inhaltliche Entscheidungen zum Modell sind noch offen, siehe unten.

## Offene Entscheidungen fürs Team

0. **Grundausrichtung (neu, wichtigste):** BetterBasket mit NOVA-Modell als Kern (Justus, Maxi) oder NutriFill als Hauptprojekt mit BetterBasket als Anwendung (Andi)? Beide haben ein echtes ML-Kernmodell; der Unterschied ist, was wir als Nutzen verkaufen.
1. **Was heißt „besser“?** Inzwischen drei Kandidaten: Nutzerziel (ein Nährwert, Prototyp), Justus' Nährwert-Maß V1, NOVA-Wahrscheinlichkeit aus dem Modell. Vorschlag: alle drei als Auswahl in der App.
2. **Nährwerte in der Ähnlichkeit?** Prototyp: nein. Justus: ja. Kompromiss: alle außer dem Ziel-Nährwert, als Variante messen.
3. **Clustering?** Als Vergleichsansatz und für Health-Washing (Maxi, Idee 4), nicht als Schritt vor KNN.
4. **Datenbasis für die Präsentation:** alle Lebensmittel mit Justus' Gruppen oder wenige handgeprüfte Gruppen?
5. **Kollateralschaden in die Sortierung?** Heute nur ein Hinweis.
6. **Filter vegan und Allergene:** nur mit positivem Nachweis oder weglassen?
7. **Persönliche Angaben und Proteinqualität:** streichen oder begründen?
8. **Kursvorgabe „drei Algorithmen mit Kreuzvalidierung“:** Laut Maxi ist ein ML-Kernmodell gewünscht; ob die Vorgabe genau so gilt, ist noch zu bestätigen.

## KI-Antworten

<!-- KI-UEBERSICHT:START -->
14 Dateien (12 offen). Automatisch erzeugt mit `scripts/ki_uebersicht.py`, nicht von Hand ändern.

| Datum | Person | Frage bzw. Inhalt | Thema | Status |
|---|---|---|---|---|
| 14.12.2026 | Justus | [Zeitplan Gantt](ki-antworten/261214_Justus_Zeitplan-Gantt.pdf) | Anhang | – |
| 14.12.2026 | Karsten | [Was nehmen wir als Baseline für den Recommender?](ki-antworten/261214_Karsten_Baseline.md) | Evaluation | offen |
| 14.12.2026 | Karsten | [Passt unser Pipeline-Diagramm (Nutzerprofil, Clustering, KNN, Ranking, Top 5)?](ki-antworten/261214_Karsten_Pipeline-Review.md) | Konzept | offen |
| 17.12.2026 | Justus | [Wie messen wir "besser"? Eigenes Maß aus allen Makronährstoffen (Kalorien, Zucker, Fette, Salz, Ballaststoffe, Eiweiß), gesunde belohnen, ungesunde bestrafen.](ki-antworten/261217_Justus_Mass-fuer-besser.md) | Modell | offen |
| 17.12.2026 | Justus | [Der reine NOVA-Ansatz geht noch zu wenig in die Tiefe. Wie könnte man ihn gut mit unserem Recommender-System verknüpfen?](ki-antworten/261217_Justus_NOVA-Projekterweiterung.md) | Modell | offen |
| 17.12.2026 | Justus | [Wie wäre der nächste Schritt für ein Recommendation System?](ki-antworten/261217_Justus_Naechster-Schritt-Recommender.md) | Modell | offen |
| 17.12.2026 | Justus | [Pipeline Struktur](ki-antworten/261217_Justus_Pipeline-Struktur.pdf) | Anhang | – |
| 17.12.2026 | Karsten | [Welche echten Machine-Learning-Use-Cases stecken in den Daten (auch Geschmack, Einsatzgebiete, externe Daten), und wie machbar sind sie?](ki-antworten/261217_Karsten_ML-Use-Cases.md) | Modell | offen |
| 18.12.2026 | Andi | [Wir laufen mit BetterBasket Gefahr, eher eine Datenanalyse als ein Data-Science-Projekt zu bauen. Welche andere Value Proposition auf Basis von Open Food Facts erlaubt echte Machine-Learning-Modelle mit spannendem Nutzen?](ki-antworten/261218_Andi_Neue-Value-Proposition.md) | Konzept | offen |
| 18.12.2026 | Justus | [Wie gut lässt sich die Kategorie aus Produktname, Zutaten und Nährwerten vorhersagen, jeweils einzeln und kombiniert?](ki-antworten/261218_Justus_B1-Merkmalsvergleich.md) | Modell | offen |
| 18.12.2026 | Justus | [Kann man die Kernwerte und die Kategorien anhand der Zutatenliste vorhersagen, wenn wir den "vollständigen" Datensatz als Trainingsdaten nehmen?](ki-antworten/261218_Justus_Kernwerte-und-Kategorie-aus-Zutaten.md) | Modell | offen |
| 18.12.2026 | Justus | ["Schritt 1: Datensatz mit ML auffüllen (Kernwerte aus Zutaten, Kategorie aus Zutaten und Name, Ballaststoffe aus Zutaten). Schritt 2: NOVA mit ML auf dem aufgefüllten Datensatz vorhersagen und mit Nutri-Score und persönlichen Präferenzen in einen Recommender einbauen. Ist das mit dem vorhandenen Datensatz machbar, und inwieweit macht das Auffüllen mit ML Sinn?"](ki-antworten/261218_Justus_Machbarkeit-Gesamtplan.md) | Konzept | offen |
| 18.12.2026 | Karsten | [Taugen B1 (Kategorie vorhersagen) und B2 (Ballaststoffe schätzen) als überwachtes ML-Kernmodell?](ki-antworten/261218_Karsten_B1-B2-Machbarkeit.md) | Modell | offen |
| 18.12.2026 | Maxi | [Welche echten Machine-Learning-Use-Cases stecken in den Daten (auch Geschmack, Einsatzgebiete, externe Daten), und wie machbar sind sie?](ki-antworten/261218_Maxi_ML-Ideen.md) | Modell | offen |
<!-- KI-UEBERSICHT:ENDE -->

**Kernaussagen der neueren Antworten**

- **ML-Use-Cases (Karsten, 17.12.):** Kandidaten mit Zielvariable bewertet; Nutri-Score, Eco-Score und vegan ausgeschlossen wegen Data Leakage. Favoriten: Kategorie, Ballaststoffe, NOVA, Ersatzpaare als Testmaßstab, Clustering.
- **ML-Ideen (Maxi, 18.12.):** Vier Prüffragen je Idee, Blickwinkel „fehlende Daten“, NOVA als stärkste Idee (FoodProX, Nature Communications 2023), Train/Test nach Marke trennen.
- **NOVA-Projekterweiterung (Justus, 17.12.):** NOVA-Wahrscheinlichkeit als „besser“-Achse, Kalibrierung, SHAP-Erklärungen, Ablation A (Nährwerte) / B (plus Kategorie) / C (plus Zutaten), Halbtages-Check Baseline gegen A.
- **Maß für „besser“ (Justus, 17.12.):** V1 aus vier Strafen und drei Belohnungen mit gleichem Gewicht, Rangkorrelation 0,75 mit dem Nutri-Score.
- **Neue Value Proposition (Andi, 18.12.):** NutriFill (Daten vervollständigen) als Hauptprojekt, DataGuard (Fehler finden) davor, BetterBasket als Anwendung; nur rund 20.000 Produkte haben Zutaten ohne Nährwerte.

## Abgleich mit dem Zeitplan (Gantt-Chart)

| Woche | Aufgabe | Stand | Wo |
|---|---|---|---|
| W1 | Scope, Aufgabe, Rollen | erledigt; Grundausrichtung nach Coach-Feedback neu offen (Entscheidung 0) | Capstone-Sheet |
| W1 | Daten laden und bereinigen | erledigt: Justus' Bereinigung (92.924 Produkte) auf `main` | `data/off_de_clean.parquet`, `04_eda_justus.ipynb` |
| W1 | EDA | erledigt, von allen dreien; Andis Notebook noch auf Branch | `eda/`, `04_eda_justus.ipynb`, Branch `eda-andi` |
| W1 | Metriken definieren | erledigt für den Recommender | `betterbasket/evaluate.py` |
| W1 | Baseline (regelbasiert) | erledigt: B0 Nutri-Score, B1 nur Ziel, M1 nur Ähnlichkeit | `betterbasket/recommend.py` |
| W1 | Profil-Schema und Filterlogik | teilweise: 6 Ziele ja, vegan- und Allergenfilter offen | |
| W2 | Feature-Pipeline | teilweise: TF-IDF auf Name und Zutaten | `betterbasket/similarity.py` |
| W2 | Clustering | offen (Entscheidung 3) | |
| W2 | KNN und Gewichte tunen | KNN erledigt, Tuning offen | |
| W2 | Kernmodell (NOVA o. ä.) | Machbarkeit: B1/B2 geprüft (Karsten), B3/B7 läuft (Andi) | `eda/karsten_b1_b2_machbarkeit.ipynb` |
| W2 | `recommend()` | erledigt als Variante M2 Hybrid | `betterbasket/recommend.py` |
| W2 | Zwischenvergleich Baseline gegen ML | erste Fassung für den Recommender | `notebooks/karsten_mvp_durchstich.ipynb` |
| W3 | App (Streamlit) | Prototyp läuft; Erweiterung „alle Lebensmittel“ und neue Suche lokal bei Karsten | `app/` |
| W3 | Finale Evaluation, Ablationen | offen | |
| W3 | Tests, Randfälle, README | README erledigt, Tests offen | `app/README.md` |
| W3 | Präsentation, Demo | offen | |

## Wichtige Befunde aus den EDAs

- **Datenmenge:** Von 430.646 Produkten bleiben mit vollständigen, plausiblen Nährwerten, Kategorie und Zutaten rund 93.000 übrig.
- **Lücken:** Zutaten fehlen bei rund 71 %, Nährwerte bei rund 45 bis 54 %, Kategorien bei rund 54 %. Nur rund 20.000 Produkte haben Zutaten ohne Nährwerte (Andi).
- **Ballaststoffe:** fehlen in Justus' Datensatz bei 28.392 Produkten (31 %), gefüllt mit dem Gruppen-Median (Fehler 1,57 g). Das ist die Baseline für B2.
- **Gruppen:** Justus' Vergleichsgruppen senken die Nährwert-Streuung auf etwa 0,4 bis 0,6; einzelne Gruppen sind gemischt (Käse, Bonbons, Natur- und Frucht-Skyr).
- **Filter:** Leeres Allergenfeld heißt nicht „frei davon“.
- **Zutatentext enthält HTML** (`<span class="allergen">`), vor jeder Textverarbeitung entfernen.
- **Prototyp über alle Lebensmittel** (lokal bei Karsten): M2 deckt 86 % ab, Verbesserung im Median 63 %, aber 44 % Kollateralschaden.

## Aufräumen im Repo

- [ ] Andis Branch `eda-andi` per Pull Request nach `main`; Notebooks nach `eda/` verschieben
- [ ] Karstens Prototyp-Erweiterung (alle Lebensmittel, neue Suche) committen
- [ ] Justus' `CLAUDE.md` gilt seit dem Merge für alle Claude-Sessions im Repo: bewusst bestätigen
- [ ] Rollen A (Daten), B (Modell), C (Produkt) aus dem Gantt-Chart namentlich verteilen
- [x] Justus' Branch gemergt (17.12.)
- [x] `ki-antworten/` einheitlich benannt (18.12.)

## Nächste Schritte

1. Entscheidung 0 (Grundausrichtung) und 1 (was heißt „besser“) gemeinsam treffen.
2. Halbtages-Check NOVA: Baseline gegen Modell aus Nährwerten (und Nährwerte plus Name), Kreuzvalidierung nach Marke.
3. Ersatzpaare als Testset bereinigen und den Recommender damit bewerten.
4. Danach Kalibrierung, SHAP, Clustering, je nach Entscheidungen.
