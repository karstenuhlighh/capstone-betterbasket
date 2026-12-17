---
frage_id: ml-usecases
frage: Welche echten Machine-Learning-Use-Cases stecken in den Daten (auch Geschmack, Einsatzgebiete, externe Daten), und wie machbar sind sie?
person: karsten
ki: Claude
thema: Modell
datum: 2026-12-17
status: offen
---

Geprüft in drei Schritten: was unsere Daten zu Geschmack und Verwendung hergeben, welche weiteren Use Cases darin stecken, welche externen Quellen einen Mehrwert bringen. Die Zahlen sind am 17.12.2026 gemessen (deutscher Datensatz 430.646 Produkte, Justus' bereinigter Datensatz 92.924), wo nicht, steht es dabei.

## Bewertungsmaßstab

Ein Kandidat zählt nur, wenn er drei Bedingungen erfüllt:

1. **Echtes ML:** Es gibt eine Zielvariable, oder ein unüberwachtes Verfahren mit überprüfbarem Ergebnis.
2. **Kein Data Leakage:** Die Zielvariable wird nicht per Formel aus den Merkmalen berechnet.
3. **Nutzen für BetterBasket** und machbar in den verbleibenden rund zwei Wochen.

## A. Geschmack und Einsatzgebiete

**Geschmack:** Echte Geschmacksdaten wie Bewertungen gibt es nicht. Ableiten lässt sich nur das **Aroma**:

- 26.629 Produkte haben ein Aroma in der Kategorie (Schokolade 10.335, Kakao 7.606, Tomate 3.663, Kaffee 2.179 …).
- 65.679 Produkte haben ein Aroma-Wort im Namen (Erdbeer, Vanille, Zitrone …).
- **ML-Fall Aroma-Klassifikation** (mehrere Labels je Produkt möglich): Das Aroma wird aus den **Zutaten** gelernt, nicht aus dem Namen, sonst lernt das Modell nur das Wort zurück. Nutzen: eine Bedingung „gleiches Aroma“ im Recommender. **Machbar, Nutzen mittel.**
- **ML-Fall süß oder herzhaft:** Labels aus der obersten Lebensmittelgruppe (süße Snacks 24.185, salzige Snacks 6.547 …). Nutzen erst bei gruppenübergreifenden Alternativen. **Machbar, Nutzen eher gering.**

**Einsatzgebiete:** Grob ableitbar aus den Kategorien: Backen 2.425, Kochen und Zutaten 27.154, Frühstück 8.084, Snack 23.814, Brotaufstrich 9.330 Produkte.

- **ML-Fall Verwendungs-Klassifikation** aus Name und Zutaten, für Produkte ohne Kategorie. Nutzen: Alternativen über Gruppengrenzen hinweg mit gleicher Verwendung (Skyr zu Quark zum Frühstück). **Machbar, überschneidet sich aber stark mit der Kategorie-Vorhersage (B1).**
- **Grenze:** Ob sich ein Produkt wirklich zum Backen eignet (Skyr statt Schmand im Kuchen?), steht nicht in Open Food Facts. Das ginge nur mit Rezeptdaten (C3).

## B. Weitere Use Cases in unseren Daten

| # | Use Case | Typ | Datenbasis (gemessen) | Nutzen | Machbarkeit |
|---|---|---|---|---|---|
| B1 | **Kategorie vorhersagen** aus Name und Zutaten | Klassifikation | 146.929 mit Lebensmittelgruppe (48 Klassen); 63.472 mit Nährwerten, aber ohne Kategorie | hoch: mehr Produkte im Recommender | hoch |
| B2 | **Ballaststoffe schätzen** | Regression | 102.766 mit Wert; 88.138 fehlen bei sonst vollständigen Nährwerten | hoch: ermöglicht Ziel „mehr Ballaststoffe“ | hoch |
| B3 | **Verarbeitungsgrad NOVA** aus Nährwerten | Klassifikation | 110.376 mit Wert, Stufe 4 dominiert | mittel: Ziel „weniger verarbeitet“ | hoch |
| B4 | **Aroma** (siehe A) | Klassifikation, mehrere Labels | 26.629 über Kategorien | mittel | mittel: Labels erst bereinigen |
| B5 | **Ersatzpaare** (Original und reduzierte Variante derselben Marke, z. B. Fanta Orange → Fanta Orange Zero) als Testmaßstab | Bewertung, ggf. Ranking lernen | 135 grobe Treffer mit Fehlgriffen; bereinigt geschätzt 60 bis 80 | hoch als Test, zu wenig zum Trainieren | hoch |
| B6 | **Clustering** in den Gruppen | unüberwacht | alle | mittel: Vergleich zu den Kategorie-Gruppen | hoch |
| B7 | **Datenfehler finden** (z. B. Skyr mit 464 % zu vielen Kalorien) | unüberwacht, Anomalie-Erkennung | alle | mittel: weniger Fehlempfehlungen | hoch |

**Zu B2:** Ballaststoffe stecken teilweise physikalisch in den Daten. Nach EU-Recht zählen sie in den Kalorien mit (2 kcal je g), aber nicht in den Kohlenhydraten. Die Lücke zwischen angegebenen und aus den Makros berechneten Kalorien ist also teilweise Ballaststoff. Das ist kein Leakage, sondern ein legitimes Merkmal, sollte aber offen benannt werden. Den Rest muss das Modell aus Kategorie und Zutaten lernen.

**Ausgeschlossen wegen Data Leakage:** Nutri-Score, Eco-Score und vegan/vegetarisch. Open Food Facts berechnet sie per Regel aus den Merkmalen; ein Modell würde nur die Regel nachbauen.

## C. Externe Daten kombinieren

| # | Quelle | Was sie liefert | ML-Fall | Machbarkeit |
|---|---|---|---|---|
| C1 | **Open Prices** (Open Food Facts, ODbL) | 358.128 Preise, davon 258.951 in Euro | **Preis je kg schätzen** aus Kategorie, Marke, Bio-Label, Packungsgröße, Nährwerten. Neues Ziel „günstiger“. | **mittel.** Gemessen: 8.867 Produkte des bereinigten Datensatzes (9,5 %) haben einen Preis, genug zum Trainieren, zu wenig zum direkten Anzeigen. Preise aus mehreren Ländern und Jahren, daher nur als Band anzeigen („eher günstig“). |
| C2 | **Bundeslebensmittelschlüssel (BLS) 4.0** | über 7.100 Lebensmittel, bis zu 138 Nährstoffe, seit 15.12.2025 kostenlos | Produkte BLS-Einträgen zuordnen (Textabgleich), dann Mikronährstoffe schätzen | **gering bis mittel.** BLS beschreibt allgemeine Lebensmittel, keine Markenprodukte; die Zuordnung ist selbst ein ML-Problem. Lizenzdetails nicht geprüft. |
| C3 | **Rezeptdaten** (z. B. RecipeNLG, 2,2 Mio. Rezepte, englisch) | welche Zutaten in welchen Gerichten zusammen vorkommen | **Zutaten-Embeddings** (word2vec auf Zutatenlisten): was in Rezepten an derselben Stelle steht, ist austauschbar. Echte „Backen/Kochen“-Kompetenz. | **mittel.** Nur nicht-kommerzielle Forschung und Lehre (für den Kurs in Ordnung), englisch, Zuordnung über die englischen Zutaten-Tags. Spannendster Mehrwert, größtes Zeitrisiko. |
| C4 | **Glykämischer Index** (veröffentlichte Tabellen) | GI für einige tausend Lebensmittel | GI aus Nährwerten schätzen | **gering.** Vermutlich keine offene maschinenlesbare Quelle (nicht geprüft), wenige Fälle, schwache Vorhersagbarkeit. |
| C5 | **Aroma-Moleküle** (z. B. FlavorDB) | Aromastoffe je Grundzutat | Geschmacksähnlichkeit von Zutaten | **gering.** Für verarbeitete Produkte kaum übertragbar. |

## Empfehlung

| Priorität | Use Case | Warum |
|---|---|---|
| 1 | **B1 Kategorie** oder **B2 Ballaststoffe** als überwachtes Kernmodell | Erfüllt die Kursvorgabe (Baseline, drei Algorithmen, Kreuzvalidierung, Tuning) und erweitert direkt den Recommender. B1 = Klassifikation, B2 = Regression. |
| 2 | **B5 Ersatzpaare** als Testmaßstab | Eine objektive Kennzahl, ob Empfehlungen taugen (Trefferquote in den Top 5). |
| 3 | **B6 Clustering** | Unüberwachter Teil, deckt Schritt 4 aus dem Pipeline-Diagramm ab. |
| 4 (optional) | **C1 Preis-Regression** | Stärkster Mehrwert aus externen Daten, Ziel sofort verständlich. |
| Ausblick | **C3 Rezept-Embeddings**, **B4 Aroma** | Richtige Richtung für „Geschmack“ und „Backen/Kochen“, aber zu viel für die Restzeit. |

## Grenzen dieser Prüfung

- Die Zahlen zu Aroma und Verwendung zählen Produkte mit passenden Wortbestandteilen in den Kategorien. Die Label-Qualität ist nicht geprüft.
- Die Ersatzpaare beruhen auf einer groben Wortregel; 60 bis 80 nach Bereinigung ist geschätzt.
- BLS-Lizenzbedingungen und GI-Quellen vor einer Nutzung genau prüfen.

## Quellen

- [heise: Bundeslebensmittelschlüssel 4.0 öffentlich verfügbar](https://heise.de/-11123877)
- [Max Rubner-Institut: Bundeslebensmittelschlüssel](https://www.mri.bund.de/en/institutes/nutritional-behaviour/translate-to-english-arbeitsbereiche/german-nutrient-database-bundeslebensmittelschluessel-bl/)
- [RecipeNLG auf Hugging Face (Nutzungsbedingungen)](https://huggingface.co/datasets/recipe_nlg)
- [RecipeNLG Paper (INLG 2020)](https://aclanthology.org/2020.inlg-1.4)
- [Open Prices auf Hugging Face](https://huggingface.co/datasets/openfoodfacts/open-prices/tree/main)
- [Open Prices auf data.gouv.fr](https://www.data.gouv.fr/datasets/open-prices)
