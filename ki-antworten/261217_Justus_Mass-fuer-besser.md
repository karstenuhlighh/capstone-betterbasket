---
frage_id: mass-fuer-besser
frage: Wie messen wir "besser"? Eigenes Maß aus allen Makronährstoffen (Kalorien, Zucker, Fette, Salz, Ballaststoffe, Eiweiß), gesunde belohnen, ungesunde bestrafen.
person: justus
ki: Claude
thema: Modell
datum: 2026-12-17
status: offen
---

Ein eigenes, nachvollziehbares Maß trägt. Ich habe alle Makronährstoffe nach gängiger Ernährungsmeinung eingeordnet und gegen die Daten geprüft. Als Plausibilitätsprobe diente der Nutri-Score (vorhanden für 85.108 der 92.924 Produkte in `data/off_de_clean.parquet`). Jedes Merkmal wurde als Rang über alle Produkte genommen (0 bis 1).

**Einordnung der Nährstoffe**

| Nährstoff | Richtung | Begründung | Datenbefund (Rangkorrelation mit Nutri-Score) |
|---|---|---|---|
| Kalorien | bestrafen | Energiedichte | −0,42 |
| Zucker | bestrafen | WHO und DGE raten, wenig davon zu essen | −0,39 |
| gesättigte Fette | bestrafen | erhöhen das Herz-Kreislauf-Risiko | −0,48 (stärkstes Merkmal) |
| Salz | bestrafen | Bluthochdruck | −0,29 |
| Ballaststoffe | belohnen | Sättigung, Verdauung | +0,19 |
| Eiweiß | belohnen (mit Vorbehalt) | sättigt, aber allein kaum aussagekräftig | +0,01 allein, in der Mischung wichtig |
| Anteil ungesättigter Fette am Fett | belohnen | günstigere Fettzusammensetzung | +0,34 |
| Gesamtfett | neutral | zählt über gesättigte Fette und Kalorien mit | −0,41 allein, in der Regression kein Nachteil |
| Kohlenhydrate ohne Zucker (Stärke) | neutral | Vollkorn gut, Weißmehl nicht, das sehen wir nicht | +0,07 |
| Kohlenhydrate gesamt | nicht verwenden | wird von Zucker dominiert | −0,17 |

Bei den Fetten zählt der **Anteil** ungesättigter Fette, nicht die absolute Menge. Die Menge verschlechterte das Ergebnis (−0,34), der Anteil verbessert es (+0,34).

**Fünf Varianten im Vergleich** (Rangkorrelation mit Nutri-Score, gesamt | innerhalb der Gruppen)

| Variante | gesamt | in Gruppen | oberstes Fünftel: Nutri-Score A/B | unterstes Fünftel: D/E |
|---|---|---|---|---|
| V1: vier Strafen und drei Belohnungen mit gleichem Gewicht | 0,75 | 0,53 | 81 % | 96 % |
| V2: wie V1, ohne Anteil ungesättigter Fette | 0,77 | 0,55 | 83 % | 95 % |
| V3: wie V1, Belohnungen mit halbem Gewicht | 0,75 | 0,56 | 72 % | 99 % |
| V4: wie V1, Gesamtfett zusätzlich bestraft | 0,73 | 0,54 | 78 % | 96 % |
| V5: wie V1, Stärke leicht bestraft | 0,74 | 0,53 | 80 % | 96 % |

**Was daraus folgt**
- Die Unterschiede sind klein (0,73 bis 0,77). Eine lineare Regression auf alle Nährstoffe erreicht 0,79, das ist die Grenze für diese Merkmale. Weiter an den Gewichten zu drehen, um den Nutri-Score nachzubauen, lohnt sich nicht.
- Gesamtfett und Stärke zusätzlich zu bestrafen verschlechtert das Ergebnis, beide bleiben neutral.
- Die Regression bestätigt die Vorzeichen: Salz, Kalorien und Zucker sind die größten Strafen, Eiweiß und Ballaststoffe die größten Belohnungen.
- Innerhalb der Gruppen ist die Übereinstimmung niedriger (etwa 0,55), weil sich dort die Produkte ähnlicher sind. Genau dort muss die Empfehlung aber unterscheiden.

**Einschränkung**
- Der Nutri-Score ist aus denselben Nährstoffen gebaut (plus Obst, Gemüse und Nüsse, mit eigenen Regeln für Getränke, Fette und Käse). Die Übereinstimmung ist eine Plausibilitätsprobe, kein Beweis, dass das Maß "gesund" misst.
- Die Gewichte sind Annahmen. Wir legen sie als Parameter fest, dokumentieren sie und prüfen, wie sich Empfehlungen bei veränderten Gewichten ändern.
- "Besser" und "ähnlich" bleiben getrennt: Der Wert sortiert nur die Kandidaten, ob ein Produkt ein Ersatz ist, entscheiden Gruppe und Ähnlichkeit.

**Empfehlung**
V1 mit gleichen Gewichten. V3 trennt innerhalb der Gruppen minimal besser (0,56), belohnt Eiweiß und Ballaststoffe aber nur halb so stark, und das oberste Fünftel wird weniger rein (72 % statt 81 % A/B).
