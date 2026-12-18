---
frage_id: machbarkeit-gesamtplan
frage: "Schritt 1: Datensatz mit ML auffüllen (Kernwerte aus Zutaten, Kategorie aus Zutaten und Name, Ballaststoffe aus Zutaten). Schritt 2: NOVA mit ML auf dem aufgefüllten Datensatz vorhersagen und mit Nutri-Score und persönlichen Präferenzen in einen Recommender einbauen. Ist das mit dem vorhandenen Datensatz machbar, und inwieweit macht das Auffüllen mit ML Sinn?"
person: justus
ki: Claude
thema: Konzept
datum: 2026-12-18
status: offen
---

**Kurz:** Das Projekt ist machbar, und ML-Auffüllen lohnt sich. Aber nicht so, wie es geplant ist. Zwei Bausteine stützen sich auf die Zutatenliste, und gerade die fehlt bei den Produkten, die man gewinnen will. Ein dritter Baustein hätte einen Zirkelschluss.

Gemessen am 18.12.2026 auf `data/off_de.parquet` (418.810 Produkte mit Namen). Kernwerte = Energie, Zucker, Eiweiß, Fett, Salz. "Zutaten vorhanden" wie im Notebook `04_eda_justus.ipynb` (Zutaten-Tags und Text nicht leer).

## Wo stehen die Produkte heute?

| Gruppe | Produkte | NOVA da | Nutri-Score da | Ballaststoffe da |
|---|---|---|---|---|
| 1 Zutaten, Kernwerte, Kategorie (heute im Datensatz) | 96.855 | 92 % | 91 % | 69 % |
| 2 Zutaten, aber Kernwerte fehlen | 16.730 | 60 % | 7 % | 8 % |
| 3 Zutaten und Kernwerte, keine Kategorie | 6.659 | 53 % | **0 %** | 60 % |
| 4 Kernwerte und Kategorie, keine Zutaten | 35.044 | **5 %** | 93 % | 35 % |
| 5 nur Kernwerte (keine Zutaten, keine Kategorie) | 56.412 | **0 %** | **0 %** | 37 % |
| 6 weder Zutaten noch Kernwerte | 207.110 | 2 % | 0 % | 5 % |

Zwei Befunde prägen alles Weitere:

- **Ohne Kategorie gibt es keinen Nutri-Score** (Gruppen 3 und 5: 0 %). Open Food Facts braucht die Kategorie für die Formel, weil Getränke, Käse und Fette eigene Regeln haben.
- **Fast jeder NOVA-Wert stammt aus Produkten mit Zutatenliste.** Von 107.993 NOVA-Werten kommen nur 5.030 von Produkten ohne Zutaten. Open Food Facts bestimmt NOVA per Regel aus den Zutaten und Zusatzstoffen.

## Bewertung der einzelnen Bausteine

**1. Kernwerte aus der Zutatenliste: wenig Nutzen**
- Davon profitieren nur Produkte der Gruppe 2, also **16.730**.
- Der Fehler ist groß: im Mittel 80 kcal, 6 g Fett, 5,7 g Zucker je 100 g (siehe `261218_Justus_Kernwerte-und-Kategorie-aus-Zutaten.md`).
- Ein Nutri-Score aus geschätzten Werten springt dadurch leicht um eine Stufe. Für "Produkt A ist besser als B" ist das zu unsicher.
- Als Lerninhalt gut, als Datengewinn schwach. Streichen oder als Nebenexperiment führen.

**2. Kategorie aus Name und Zutaten: der wichtigste Baustein, aber mit dem Namen als Hauptquelle**
- Die großen Gewinner sind Gruppe 5 (**56.412**) und Gruppe 3 (6.659). Gruppe 5 hat **keine Zutaten**, dort trägt nur der Name, eventuell ergänzt um die Nährwerte.
- Messwerte für die 11 groben Gruppen: Name allein 82 %, Name und Nährwerte 91 % (Karsten). Für die 737 feinen Gruppen: Top-5 71 % mit Name allein (siehe `261218_Justus_B1-Merkmalsvergleich.md`).
- Damit wird für diese Produkte **auch der Nutri-Score berechenbar**. Die offizielle Formel braucht zusätzlich den Obst- und Gemüseanteil, der muss geschätzt werden. Das ist der eigentliche Hebel des ganzen Plans.

**3. Ballaststoffe aus der Zutatenliste: falsche Eingabe**
- Bei Produkten mit fehlenden Ballaststoffen sind meist die übrigen Kernwerte vorhanden. Karsten hat gezeigt, dass die **Energielücke** den Großteil erklärt: Gradient Boosting erreicht einen Fehler von 1,19 g und schlägt die beste Baseline um 43 % (`261218_Karsten_B1-B2-Machbarkeit.md`).
- Die Zutatenliste kann ergänzen ("Vollkorn", "Inulin"), fehlt aber oft. Karstens Modell nehmen, die Zutaten höchstens als Zusatzmerkmal.

**4. NOVA aus dem aufgefüllten Datensatz: Zirkelschluss vermeiden**
- Bei Produkten mit Zutatenliste rechnet Open Food Facts NOVA per Regel aus. Lernt ein Modell NOVA aus den Zutaten, baut es nur die Regel nach.
  - Messung (Produkte mit Zutaten): ohne Zusatzstoff 23 % NOVA 4, ab einem Zusatzstoff 78 %, ab drei 98 %. Das wäre Data Leakage, genau die Falle, vor der der Coach warnt.
- **Sinnvoll ist NOVA aus Nährwerten und Namen** für die Produkte **ohne Zutaten**. Das sind Gruppe 4 und 5, zusammen rund 91.000 Produkte, von denen nur 5 % ein NOVA haben (FoodProX-Idee).
- **Nie auf geschätzten Werten trainieren.** Trainiert wird nur auf echten Werten. Geschätzte Werte dürfen erst bei der Vorhersage als Eingabe dienen, mit einer Markierung. Sonst lernt das Modell die Fehler des ersten Schritts mit, und der Test sieht zu gut aus.

**5. Recommender mit Nutri-Score, NOVA und Präferenzen: machbar**
- Jede Empfehlung sollte zeigen, ob ihre Werte **gemessen oder geschätzt** sind. Bei geschätzten Werten nimmt man den Score mit Abschlag oder bricht Gleichstände zugunsten echter Werte.
- Präferenzen wie vegan und Allergene laufen über **Regeln**, nicht über ML. Unbekannte Fälle gelten nicht als erlaubt.

## Angepasster Plan

| Schritt | Modell | Eingabe | Wer profitiert |
|---|---|---|---|
| 1a | Kategorie | **Name** (+ Nährwerte, + Zutaten falls da) | Gruppen 3 und 5: rund 63.000 |
| 1b | Nutri-Score | Formel auf Kategorie und Nährwerten (kein ML) | dieselben Produkte |
| 1c | Ballaststoffe | Nährwerte, Energielücke, Kategorie (Karsten) | rund 88.000 ohne Wert |
| 2 | NOVA | **Nährwerte und Name, ohne Zutaten und Zusatzstoffe** | Gruppen 4 und 5: rund 91.000 |
| 3 | Recommender | Nutri-Score, NOVA, Präferenzen, mit Markierung "geschätzt" | |

Damit könnte der Recommender von heute **rund 93.000 auf grob 180.000 bis 190.000 Produkte** wachsen. Das ist eine Schätzung, kein durchgerechnetes Ergebnis. Wie viele Produkte wirklich dazukommen, hängt davon ab, ab welcher Sicherheit eine vorhergesagte Kategorie akzeptiert wird. Bei Karstens Schwelle von 0,8 wäre es etwa die Hälfte der Gruppe 5.

**Gruppe 6** (207.110, nur Name) bleibt außen vor. Aus dem Namen allein lassen sich keine verlässlichen Nährwerte schätzen.

## Lohnt sich das Auffüllen mit ML?

**Ja, aber gezielt:**
- **Es lohnt sich**, wo eine Formel oder Regel *nicht* greift und wo viele Produkte gewonnen werden: Kategorie aus dem Namen, Ballaststoffe, NOVA ohne Zutaten.
- **Es lohnt sich nicht**, wo Open Food Facts den Wert per Regel ohnehin berechnen kann (NOVA mit Zutaten, Nutri-Score, vegan) oder wo es nur wenige Produkte trifft (Kernwerte aus Zutaten).

**Zeitrisiko:** Tag 5 von 15. Drei Modelle mit Baseline, Kreuzvalidierung und Ablation, dazu Recommender und App, sind für drei Personen knapp, aber machbar. B1 und B2 sind von Karsten schon geprüft. Kernwerte aus Zutaten als Erstes streichen, wenn die Zeit eng wird.
