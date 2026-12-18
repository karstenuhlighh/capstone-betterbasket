"""Weltweite Produkte mit Ballaststoff-Angabe für B2 (Trainingsdaten-Variante).

Liest data/raw/food.parquet und schreibt data/raw/world_fiber.parquet (nicht im Repo):
alle Produkte AUSSERHALB Deutschlands mit Ballaststoffen und den sieben Kern-Nährwerten.
Deutsche Produkte bleiben bewusst draußen, damit sie nie doppelt in Training und Test landen.

Aufruf:  uv run python scripts/build_world_fiber.py
"""
from pathlib import Path

import duckdb

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
SRC = (RAW / "food.parquet").as_posix()
OUT = (RAW / "world_fiber.parquet").as_posix()

NUTRIENTS = {
    "energy-kcal": "energy_kcal_100g", "fat": "fat_100g", "saturated-fat": "saturated_fat_100g",
    "carbohydrates": "carbohydrates_100g", "sugars": "sugars_100g", "fiber": "fiber_100g",
    "proteins": "proteins_100g", "salt": "salt_100g",
}


def nutrient(name: str) -> str:
    return f"""list_filter(nutriments, lambda x: x.name = '{name}')[1]."100g\""""


def main() -> None:
    cols = ",\n        ".join(f"{nutrient(k)} AS {v}" for k, v in NUTRIENTS.items())
    query = f"""
    SELECT * FROM (
      SELECT code, brands, food_groups_tags, countries_tags,
        {cols}
      FROM '{SRC}'
      WHERE NOT list_contains(countries_tags, 'en:germany')
    )
    WHERE fiber_100g IS NOT NULL AND energy_kcal_100g IS NOT NULL AND fat_100g IS NOT NULL
      AND saturated_fat_100g IS NOT NULL AND carbohydrates_100g IS NOT NULL
      AND sugars_100g IS NOT NULL AND proteins_100g IS NOT NULL AND salt_100g IS NOT NULL
    """
    con = duckdb.connect()
    con.sql(f"COPY ({query}) TO '{OUT}' (FORMAT parquet, COMPRESSION zstd)")
    print(con.sql(f"SELECT count(*) FROM '{OUT}'").fetchall()[0][0], "Produkte geschrieben nach", OUT)


if __name__ == "__main__":
    main()
