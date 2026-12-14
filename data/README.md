# BetterBasket: Daten

Deutscher Ausschnitt aus Open Food Facts für das Capstone-Projekt (Gruppe 2).

## Dateien

- `off_de.parquet`: Arbeitsdatei, 430.646 Produkte (countries_tags enthält en:germany), 42 MB.
  Nährwerte je 100 g als flache Spalten (`energy_kcal_100g`, `fat_100g`, `saturated_fat_100g`, `carbohydrates_100g`,
  `sugars_100g`, `fiber_100g`, `proteins_100g`, `salt_100g`, `sodium_100g`).
  Produktname und Zutaten bevorzugt auf Deutsch, sonst Hauptsprache.
  Dazu Kategorien (`categories_tags`), Labels, Allergene, Zusatzstoffe, NOVA, Nutri-Score, Scan-Zahlen.
- `off_de_sample_1000.csv`: Stichprobe zum Reinschauen (Semikolon-getrennt, ohne Listen-Spalten).
- `STAND.md`: Abrufdatum, Filter, Lizenz.
- `raw/food.parquet`: kompletter Export (7,85 GB). **Nicht im Repo**, nur für den Neuaufbau nötig.

## Laden in pandas

```python
import pandas as pd
df = pd.read_parquet("data/off_de.parquet")
```

## Bekannte Datenlücken (Stand 14.12.2026)

- Nährwerte bei rund 55 % der Produkte, Kategorien bei 44 %, Ballaststoffe bei 27 %, Nutri-Score bei 29 %.
- Vollständige Kernwerte (kcal, Zucker, Protein, Fett, Salz) plus Kategorie: 132.845 Produkte.
- 173 Produkte mit unmöglichen Werten (z. B. über 100 g je 100 g).
- Kategorie-Tags teils falsch (Community-gepflegt), Namen teils nur auf Französisch.

## Neu aufbauen (nur bei Bedarf)

Aus dem Projektordner:

```powershell
mkdir data\raw
curl.exe -L -o data\raw\food.parquet "https://huggingface.co/datasets/openfoodfacts/product-database/resolve/main/food.parquet?download=true"
uv run python scripts\build_off_de.py
```

Die Datei einmal komplett laden, nicht über das Netz direkt abfragen: Hugging Face drosselt die vielen Teilanfragen (HTTP 429).

## Lizenz

ODbL 1.0. In der App anzeigen: "Contains data from Open Food Facts, available under the Open Database License".
