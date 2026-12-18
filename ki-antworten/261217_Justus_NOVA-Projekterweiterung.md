---
frage_id: nova-projekterweiterung
frage: Der reine NOVA-Ansatz geht noch zu wenig in die Tiefe. Wie könnte man ihn gut mit unserem Recommender-System verknüpfen?
person: justus
ki: Claude
thema: Modell
datum: 2026-12-17
status: offen
---

Der Verarbeitungsgrad wird erst richtig interessant, wenn er nicht neben dem Recommender steht, sondern drei Aufgaben darin übernimmt: das Ziel liefern, die Empfehlung erklären und die Auswertung möglich machen.

## Idee: Das NOVA-Modell wird der "besser"-Teil des Recommenders

**1. Ein Wahrscheinlichkeitswert statt einer Note (Schritt 6, Re-Ranking)**
- Das Modell sagt nicht nur "NOVA 4", sondern die Wahrscheinlichkeit für "stark verarbeitet", zum Beispiel 0,83. Das ist ein stufenloses Maß, das für **alle** Produkte existiert, auch für die 7,5 % ohne NOVA und die 7,9 % mit unbrauchbarer Zutatenliste.
- Es geht als zweite Achse neben unser Nährwert-Maß (V1) ins Re-Ranking. Das Nutzerprofil gewichtet dann "gesündere Nährwerte" gegen "weniger verarbeitet".
- **DS-Tiefe:** Die Wahrscheinlichkeiten müssen kalibriert sein (sagt das Modell 0,8, sollen auch etwa 80 % wirklich NOVA 4 sein). Das prüft man mit Kalibrierungskurve und Brier-Score und korrigiert es notfalls (Platt- oder isotone Kalibrierung).

**2. Empfehlungen als "nächstes besseres Gegenstück" (Counterfactual)**
- Aus dem Erklärbarkeits-Feld kommt die Idee der *Counterfactual Explanation*: Was ist die kleinste Änderung, damit das Modell anders entscheidet? Bei uns ist das wörtlich die Empfehlung: **das ähnlichste echte Produkt in derselben Gruppe, das das Modell als deutlich weniger verarbeitet einstuft.**
- Damit verschmelzen KNN (Schritt 5) und Modell: Gesucht wird nicht "ähnlich" und danach "besser", sondern der kürzeste Weg über die Grenze.

**3. Erklärungen mit SHAP**
- Für jedes Produkt zeigen SHAP-Werte, welche Nährwerte die Verarbeitungs-Einschätzung treiben. Für ein Paar Original und Empfehlung zeigt der Unterschied, *warum* die Alternative besser ist: "Dein Produkt wirkt stark verarbeitet vor allem wegen Zucker und Salz. Die Alternative hat 40 % weniger Zucker, das senkt die Einschätzung am stärksten."
- Das ist die erklärbare Empfehlung, die die Struktur-PDF verlangt, aber datengetrieben statt von Hand formuliert.

**4. Die Auswertung, die uns bisher fehlt**
- Wir haben keine Klicks, also keine echten Treffer. Das Modell und die vorhandenen NOVA-Noten geben uns messbare Ersatzgrößen:
  - **Verbesserungsquote:** Anteil Empfehlungen mit niedrigerem echtem NOVA (bei Produkten, wo es bekannt ist).
  - **Ähnlichkeit:** Abstand der Nährwerte und Zutaten zwischen Original und Empfehlung.
  - **Abwägungskurve:** Wie viel Ähnlichkeit kostet wie viel Verbesserung? Je nach Gewichtung entsteht eine Kurve (Pareto-Front). Die lässt sich gut zeigen und begründet, welche Gewichtung wir wählen.
  - **Abdeckung:** Für wie viele Produkte finden wir überhaupt eine bessere Alternative?

## Eine Ablationsstudie als methodischer Kern

Wir trainieren das NOVA-Modell in drei Varianten und vergleichen sie:

| Variante | Merkmale | Frage |
|---|---|---|
| A | nur Nährwerte | Verrät die Nährwerttabelle die Verarbeitung? |
| B | Nährwerte und Kategorie | Wie viel bringt die Produktart? |
| C | dazu Zutaten-Tags | Obergrenze (NOVA wird aus Zutaten berechnet, hier lernt das Modell die Regel) |

Der Abstand zwischen A und C zeigt, wie viel Information in der Zutatenliste steckt. Variante A ist die, die in der App für Produkte ohne Zutaten zählt. Dazu kommen Baselines (häufigste Klasse, Regel nur nach Zucker und Salz) und mindestens drei Modelle mit Kreuzvalidierung, aufgeteilt nach Marke oder Gruppe, damit keine Schwester-Sorten in Training und Test stehen.

## Die Geschichte für die Präsentation

"Wir können an der Nährwerttabelle erkennen, wie stark ein Produkt verarbeitet ist (Modell mit Kennzahl X). Damit finden wir für jedes Produkt die ähnlichste, weniger verarbeitete Alternative und erklären, woran es liegt."

## So würde ich anfangen

1. Baseline und Variante A für NOVA mit gruppierter Kreuzvalidierung. Daran sehen wir, ob das Signal stark genug ist. Liegt Variante A kaum über der Baseline, trägt die Idee nicht, und das wissen wir nach einem halben Tag.
2. Wenn ja: Kalibrierung und SHAP.
3. Dann KNN in der Gruppe plus Re-Ranking mit der Wahrscheinlichkeit und die Auswertung mit Abwägungskurve.
