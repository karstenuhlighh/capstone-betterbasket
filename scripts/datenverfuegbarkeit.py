"""Datenverfügbarkeit je Kandidaten-Kategorie: wie viele Produkte haben ALLE nötigen Angaben?

Zeilen sind kumulativ zu lesen, wo "und" steht (Schnittmenge).
Bereinigungsregeln (Entwurf, siehe unten in PLAUSIBEL):
  - alle Kern-Nährwerte zwischen 0 und 100 g, Energie 0 bis 900 kcal
  - Zucker <= Kohlenhydrate, gesättigte Fette <= Fett
  - Energie passt grob zu den Makros: |kcal - (4*KH + 4*Protein + 9*Fett)| <= 25 % (mind. 15 kcal Toleranz)
  - Produkt nicht als veraltet markiert

Aufruf:  uv run python scripts/datenverfuegbarkeit.py
"""
from pathlib import Path

import duckdb
import pandas as pd

DATA = (Path(__file__).resolve().parent.parent / "data" / "off_de.parquet").as_posix()

KATEGORIEN = {
    "Müsli": ["en:mueslis"],
    "Frühstücksflocken": ["en:breakfast-cereals"],
    "Joghurt": ["en:yogurts"],
    "Müsliriegel": ["en:cereal-bars"],
    "Protein-Riegel": ["en:protein-bars"],
    "Brötchen": ["en:bread-rolls"],
}

KERN = ["energy_kcal_100g", "fat_100g", "saturated_fat_100g", "carbohydrates_100g",
        "sugars_100g", "proteins_100g", "salt_100g"]

NAME_OK = "product_name IS NOT NULL AND length(trim(product_name)) >= 3"
KERN_OK = " AND ".join(f"{c} IS NOT NULL" for c in KERN)
ZUTATEN_OK = "len(ingredients_tags) > 0"
FIBER_OK = "fiber_100g IS NOT NULL"
ALLERGEN_OK = "(len(allergens_tags) > 0 OR len(traces_tags) > 0)"
VEGAN_BEKANNT = ("(list_contains(ingredients_analysis_tags, 'en:vegan') "
                 "OR list_contains(ingredients_analysis_tags, 'en:non-vegan'))")
VEGI_BEKANNT = ("(list_contains(ingredients_analysis_tags, 'en:vegetarian') "
                "OR list_contains(ingredients_analysis_tags, 'en:non-vegetarian'))")
PLAUSIBEL = (
    " AND ".join(f"{c} BETWEEN 0 AND 100" for c in KERN if c != "energy_kcal_100g")
    + " AND energy_kcal_100g BETWEEN 0 AND 900"
    + " AND sugars_100g <= carbohydrates_100g + 0.5"
    + " AND saturated_fat_100g <= fat_100g + 0.5"
    + " AND abs(energy_kcal_100g - (4*carbohydrates_100g + 4*proteins_100g + 9*fat_100g))"
      " <= greatest(15, 0.25 * energy_kcal_100g)"
    + " AND coalesce(obsolete, false) = false"
)

ZEILEN = [
    ("Produkte insgesamt", "TRUE"),
    ("verwertbarer Produktname", NAME_OK),
    ("vollständige Kern-Nährwerte (7)", KERN_OK),
    ("  zusätzlich Ballaststoffe", f"{KERN_OK} AND {FIBER_OK}"),
    ("Zutatenliste (Tags)", ZUTATEN_OK),
    ("Name und Nährwerte und Zutaten", f"{NAME_OK} AND {KERN_OK} AND {ZUTATEN_OK}"),
    ("  davon plausibel (Bereinigung)", f"{NAME_OK} AND {KERN_OK} AND {ZUTATEN_OK} AND {PLAUSIBEL}"),
    ("  davon vegan-Status bekannt", f"{NAME_OK} AND {KERN_OK} AND {ZUTATEN_OK} AND {PLAUSIBEL} AND {VEGAN_BEKANNT}"),
    ("  davon vegetarisch-Status bekannt", f"{NAME_OK} AND {KERN_OK} AND {ZUTATEN_OK} AND {PLAUSIBEL} AND {VEGI_BEKANNT}"),
    ("  davon Allergen-/Spuren-Angabe", f"{NAME_OK} AND {KERN_OK} AND {ZUTATEN_OK} AND {PLAUSIBEL} AND {ALLERGEN_OK}"),
    ("nur Name und Nährwerte, plausibel (ohne Zutaten)", f"{NAME_OK} AND {KERN_OK} AND {PLAUSIBEL}"),
]


def main() -> None:
    res = {}
    for name, tags in KATEGORIEN.items():
        kat = " OR ".join(f"list_contains(categories_tags, '{t}')" for t in tags)
        sel = ", ".join(f"count(*) FILTER (WHERE {cond})" for _, cond in ZEILEN)
        res[name] = duckdb.sql(f"SELECT {sel} FROM '{DATA}' WHERE {kat}").fetchall()[0]
    df = pd.DataFrame(res, index=[z for z, _ in ZEILEN])
    pct = (df / df.iloc[0] * 100).round(0).astype(int).astype(str) + " %"
    out = df.astype(str) + " (" + pct + ")"
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(out.to_string())
    df.to_csv(Path(DATA).parent / "datenverfuegbarkeit.csv", sep=";")


if __name__ == "__main__":
    main()
