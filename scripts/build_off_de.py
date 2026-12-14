"""Open Food Facts: deutschen Ausschnitt als flache Arbeitsdatei erzeugen.

Liest data/raw/food.parquet (vorher einmal von Hugging Face laden, siehe README),
filtert auf Produkte mit countries_tags = en:germany und schreibt
data/off_de.parquet (+ kleine Stichprobe als CSV).

Aufruf:  .venv\\Scripts\\python scripts\\build_off_de.py
Lizenz der Daten: ODbL, Quelle Open Food Facts.
"""
from datetime import date
from pathlib import Path

import duckdb

SRC = (Path(__file__).resolve().parent.parent / "data" / "raw" / "food.parquet").as_posix()
SRC_URL = "https://huggingface.co/datasets/openfoodfacts/product-database/resolve/main/food.parquet"
OUT = Path(__file__).resolve().parent.parent / "data"

# Nährwerte je 100 g, die als eigene Spalte herausgezogen werden
NUTRIENTS = {
    "energy-kcal": "energy_kcal_100g",
    "fat": "fat_100g",
    "saturated-fat": "saturated_fat_100g",
    "carbohydrates": "carbohydrates_100g",
    "sugars": "sugars_100g",
    "fiber": "fiber_100g",
    "proteins": "proteins_100g",
    "salt": "salt_100g",
    "sodium": "sodium_100g",
}


def text_de(col: str) -> str:
    """Deutschen Text aus Liste [{lang, text}] nehmen, sonst 'main', sonst den ersten."""
    return f"""coalesce(
        list_filter({col}, lambda x: x.lang = 'de')[1].text,
        list_filter({col}, lambda x: x.lang = 'main')[1].text,
        {col}[1].text)"""


def nutrient(name: str) -> str:
    return f"""list_filter(nutriments, lambda x: x.name = '{name}')[1]."100g\""""


def main() -> None:
    OUT.mkdir(exist_ok=True)
    con = duckdb.connect()

    nutrient_cols = ",\n        ".join(f"{nutrient(k)} AS {v}" for k, v in NUTRIENTS.items())
    query = f"""
    SELECT
        code,
        {text_de('product_name')} AS product_name,
        brands,
        quantity,
        categories,
        categories_tags,
        food_groups_tags,
        labels_tags,
        allergens_tags,
        traces_tags,
        {text_de('ingredients_text')} AS ingredients_text,
        ingredients_tags,
        ingredients_analysis_tags,
        ingredients_n,
        additives_n,
        additives_tags,
        with_sweeteners,
        with_non_nutritive_sweeteners,
        nova_group,
        nutriscore_grade,
        nutriscore_score,
        environmental_score_grade,
        nutrition_data_per,
        no_nutrition_data,
        {nutrient_cols},
        completeness,
        popularity_key,
        unique_scans_n,
        countries_tags,
        stores,
        last_modified_t,
        obsolete
    FROM '{SRC}'
    WHERE list_contains(countries_tags, 'en:germany')
    """
    out_file = OUT / "off_de.parquet"
    con.sql(f"COPY ({query}) TO '{out_file.as_posix()}' (FORMAT parquet, COMPRESSION zstd)")

    t = f"'{out_file.as_posix()}'"
    n = con.sql(f"SELECT count(*) FROM {t}").fetchall()[0][0]
    con.sql(f"COPY (SELECT * EXCLUDE (categories_tags, food_groups_tags, labels_tags, allergens_tags, traces_tags, "
            f"ingredients_tags, ingredients_analysis_tags, additives_tags, countries_tags) "
            f"FROM {t} USING SAMPLE 1000 ROWS (reservoir, 42)) "
            f"TO '{(OUT / 'off_de_sample_1000.csv').as_posix()}' (HEADER, DELIMITER ';')")

    (OUT / "STAND.md").write_text(
        f"# Datenstand\n\n- Quelle: {SRC_URL}\n- Abgerufen: {date.today().isoformat()}\n"
        f"- Filter: countries_tags enthält en:germany\n- Zeilen: {n}\n"
        f"- Lizenz: ODbL 1.0, \"Contains data from Open Food Facts, available under the Open Database License\"\n",
        encoding="utf-8",
    )
    print(f"{n} Produkte -> {out_file}")


if __name__ == "__main__":
    main()
