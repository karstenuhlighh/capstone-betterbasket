# BetterBasket: Wo wir stehen

Stand: Donnerstag, 17.12.2026, Tag 4 von 15 laut Zeitplan (Woche 1)

Quellen: alle Dateien in `ki-antworten/` (Baseline, Pipeline-Review, nächster Schritt, Gantt-Chart), die EDAs von Andi (`eda-andi`) und Justus (`justus_eda`) und der Prototyp auf `main`.

## Kurzfassung

- **Woche 1 ist inhaltlich fast fertig.** Daten, EDA, Kennzahlen und Baselines stehen.
- **Teile von Woche 2 und 3 gibt es schon als Prototyp:** KNN in der Gruppe, `recommend()`, Vergleich Baseline gegen Modell, Streamlit-App.
- **Der Engpass sind Entscheidungen, nicht Code.** Vor allem: Was heißt „besser“, und gehören Nährwerte in die Ähnlichkeit?
- **Unsere Arbeit liegt verstreut:** zwei Branches sind nicht gemergt, eine Erweiterung des Prototyps liegt nur lokal bei Karsten.

## Abgleich mit dem Zeitplan (Gantt-Chart)

| Woche | Aufgabe | Stand | Wo |
|---|---|---|---|
| W1 | Scope, Aufgabe, Rollen | erledigt, Rollen A/B/C noch nicht namentlich verteilt | Capstone-Sheet |
| W1 | Daten laden und bereinigen | erledigt, zweimal: Prototyp-Regeln (3 Gruppen) und Justus' Bereinigung (92.924 Produkte) | `betterbasket/data.py`, `justus_eda` |
| W1 | EDA | erledigt, von allen dreien | `eda/`, `eda-andi`, `justus_eda` |
| W1 | Metriken definieren | erledigt: Abdeckung, Trefferquote, Verbesserung, Ähnlichkeit, Kollateralschaden | `betterbasket/evaluate.py` |
| W1 | Baseline (regelbasiert) | erledigt: B0 Nutri-Score, B1 nur Ziel, M1 nur Ähnlichkeit | `betterbasket/recommend.py` |
| W1 | Profil-Schema und Filterlogik | teilweise: 6 Ziele ja; vegan- und Allergenfilter offen | |
| W2 | Feature-Pipeline (Nährwerte, Zutaten-NLP) | teilweise: TF-IDF auf Name und Zutaten; Nährwerte bewusst nicht in der Ähnlichkeit (siehe Entscheidung 2) | `betterbasket/similarity.py` |
| W2 | Clustering | offen (siehe Entscheidung 3) | |
| W2 | KNN und Gewichte tunen | KNN erledigt, Tuning offen | |
| W2 | Proteinqualität | offen; laut EDA nur bei Protein-Riegeln aussagekräftig | `eda/karsten_zutaten_merkmale.ipynb` |
| W2 | `recommend()` (Filter und Score) | erledigt als Variante M2 Hybrid | `betterbasket/recommend.py` |
| W2 | Zwischenvergleich Baseline gegen ML | erste Fassung erledigt | `notebooks/karsten_mvp_durchstich.ipynb` |
| W3 | App (Streamlit) | Prototyp läuft; UI-Entwurf liegt vor | `app/` |
| W3 | Finale Evaluation, Ablationen | Ablationen angelegt (B1, M1), Handbewertung offen | |
| W3 | Tests, Randfälle, README | README erledigt, Tests offen | `app/README.md` |
| W3 | Präsentation, Demo | offen | |

## Was die KI-Antworten empfehlen, und was davon umgesetzt ist

**Baseline (Karsten):** Jede Baseline an zwei Dingen messen, nämlich Ziel verbessert und taugt als Ersatz. Empfohlen: Zufall, Nutri-Score, nur Ziel, nur Ähnlichkeit.
- Umgesetzt: Nutri-Score (B0), nur Ziel (B1), nur Ähnlichkeit (M1).
- Offen: Zufalls-Baseline, Blindtest mit 20 Fällen.

**Pipeline-Review (Karsten):**
1. Clustering plus KNN hintereinander ist doppelt: Im Prototyp ersetzt die Produktgruppe das Clustering.
2. Persönliche Angaben ändern beim Einzelprodukt wenig: noch nicht eingebaut, Entscheidung offen.
3. Gewichtung offenlegen: erledigt, jede Empfehlung zeigt ihren Grund („Zucker −45 %, Ähnlichkeit 0,62“).
4. Block Evaluation fehlt: erledigt (`evaluate.py`).
5. „Deine Wahl ist schon gut“: erledigt. Portionen bzw. je 100 kcal: offen.

**Nächster Schritt (Justus):** Erst „besser“ klären, dann Baseline, KNN in der Gruppe, Vergleich.
- Baseline, KNN und Vergleich gibt es schon im Prototyp (B0, M2, `evaluate.py`).
- Neu und sinnvoll: die Qualitätsmarker `energy_suspect` (ausschließen) und `ing_low_quality` (Zutaten geringer gewichten).
- Abweichend: „besser“ als Nutri-Score/NOVA statt Nutzerziel, Nährwerte in der Ähnlichkeit (Entscheidungen 1 und 2).

## Wichtige Befunde aus den EDAs

- **Datenmenge:** Von 430.646 Produkten bleiben mit vollständigen, plausiblen Nährwerten, Kategorie und Zutaten rund 93.000 bis 97.000 übrig (Andi und Justus kommen unabhängig auf ähnliche Zahlen).
- **Gruppen:** Justus' automatische Vergleichsgruppen (737 Gruppen, mindestens 50 Produkte) senken die Nährwert-Streuung auf etwa 0,4 bis 0,6. Einzelne Gruppen sind gemischt (Käse, Bonbons).
- **Filter:** Leeres Allergenfeld heißt nicht „frei davon“. Vegan/vegetarisch ist nur für einen Teil bekannt (Andi, Karsten).
- **Nutri-Score:** fehlt bei vielen Produkten, eignet sich aber als Prüfmaßstab (Andi).
- **Zutaten-Merkmale:** Vollkorn bringt bei Müsli keinen Unterschied, Süßstoff ist mit Zucker redundant, Proteinquelle nur bei Protein-Riegeln relevant (Karsten).
- **Prototyp über alle Lebensmittel** (lokal bei Karsten, noch nicht im Repo): M2 deckt 86 % der Fälle ab, Verbesserung im Median 63 %, aber 44 % der Empfehlungen haben einen Kollateralschaden.

## Offene Entscheidungen fürs Team

1. **Was heißt „besser“?** Nutzerziel (weniger Zucker, mehr Protein …), allgemeiner Score (Nutri-Score, NOVA) oder beides als Auswahl?
2. **Nährwerte in der Ähnlichkeit?** Prototyp: nein, sonst fallen gerade die besseren Produkte heraus. Justus: ja. Kompromiss: alle Nährwerte außer dem Ziel-Nährwert.
3. **Clustering?** Zeitplan, Andi und Justus sehen es vor; Pipeline-Review hält es neben Gruppen plus KNN für doppelt. Möglicher Mittelweg: Clustering nur als Vergleichsansatz oder zum Teilen gemischter Gruppen (Käse, Bonbons).
4. **Datenbasis für die Präsentation:** 3 Gruppen (stabil, handgeprüft) oder alle Lebensmittel mit Justus' Gruppen (breiter, mehr Ausreißer)?
5. **Kollateralschaden in die Sortierung?** Heute nur ein Hinweis; ein Kokos-Joghurt mit fünfmal mehr gesättigtem Fett landete auf Platz 1.
6. **Filter vegan und Allergene:** nur mit positivem Nachweis (sicher, weniger Treffer) oder weglassen?
7. **Persönliche Angaben und Proteinqualität:** im Zeitplan, laut Review bzw. EDA für den MVP wenig Nutzen. Streichen oder begründen?
8. **Pflicht aus dem Kurs:** Gelten „mindestens drei Algorithmen mit Kreuzvalidierung“ auch fürs Capstone? Beim Coach klären.

## Aufräumen im Repo

- Andis Branch `eda-andi` und Justus' Branch `justus_eda` nach `main` bringen. Notebooks dabei nach `eda/` verschieben.
- Justus' `CLAUDE.md` gilt nach dem Merge für alle Claude-Sessions im Repo. Bewusst entscheiden.
- Karstens Erweiterung „Alle Lebensmittel“ committen, sobald `off_de_clean.parquet` auf `main` ist.
- Rollen A (Daten), B (Modell), C (Produkt) aus dem Gantt-Chart namentlich verteilen.

## Vorschlag für die nächsten Schritte

1. Entscheidungen 1 bis 4 gemeinsam treffen (30 Minuten reichen).
2. Branches mergen, damit alle auf demselben Stand arbeiten.
3. Handbewertung starten: 30 Produkte, je Empfehlung „taugt als Ersatz? ja/nein“. Das ist die Kennzahl, die uns noch fehlt.
4. Danach Clustering und Tuning, je nach Entscheidung 3.

Hinweis: Im Pipeline-Review steht „PM-Meeting 19.12.“. Der 19.12.2026 ist ein Samstag, gemeint ist vermutlich Freitag, der 18.12.
