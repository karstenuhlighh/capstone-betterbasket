"""Hebel-Analyse: welcher Nährwert ist je Kategorie der wichtigste Hebel?

Definition (Entwurf, in der Gruppe abstimmen):
    Gewinn = Abstand vom typischen Produkt (Median) zu den besten 10 %
             (P10 bei "weniger ist besser", P90 bei "mehr ist besser"),
             geteilt durch eine Tagesreferenz, in Prozent.
    Referenzen: EU-Referenzwerte LMIV Anhang XIII (Energie, ges. Fett, Zucker,
    Salz, Protein), Ballaststoffe DGE-Richtwert 30 g. Alles je 100 g.
    Werte außerhalb 0..100 g (Energie 0..1000 kcal) werden ignoriert.

Aufruf:  uv run python scripts/hebel_analyse.py
"""
from pathlib import Path

import duckdb
import pandas as pd

DATA = (Path(__file__).resolve().parent.parent / "data" / "off_de.parquet").as_posix()

CATEGORIES = {
    "en:bread-rolls": "Brötchen",
    "en:breakfast-cereals": "Frühstücksflocken",
    "en:mueslis": "Müsli",
    "en:yogurts": "Joghurt",
    "en:spreads": "Brotaufstriche (alle)",
    "en:sweet-spreads": "Süße Aufstriche",
    "en:cocoa-and-hazelnuts-spreads": "Nuss-Nougat-Creme",
    "en:cereal-bars": "Müsliriegel",
    "en:sodas": "Erfrischungsgetränke",
}

# Spalte: (Anzeigename, Referenz, Richtung -1 = weniger ist besser, +1 = mehr ist besser, Obergrenze)
NUTRIENTS = {
    "fiber_100g": ("Ballaststoffe", 30, 1, 100),
    "proteins_100g": ("Protein", 50, 1, 100),
    "salt_100g": ("Salz", 6, -1, 100),
    "sugars_100g": ("Zucker", 90, -1, 100),
    "saturated_fat_100g": ("ges. Fett", 20, -1, 100),
    "energy_kcal_100g": ("Energie", 2000, -1, 1000),
}
MIN_N = 30  # darunter gilt der Wert als unsicher


def main() -> None:
    rows = []
    for tag, cat in CATEGORIES.items():
        for col, (name, ref, direction, upper) in NUTRIENTS.items():
            n, p10, med, p90 = duckdb.sql(f"""
                SELECT count({col}), quantile_cont({col}, 0.1), median({col}), quantile_cont({col}, 0.9)
                FROM '{DATA}'
                WHERE list_contains(categories_tags, '{tag}') AND {col} BETWEEN 0 AND {upper}
            """).fetchall()[0]
            if not n:
                continue
            best = p10 if direction < 0 else p90
            gain = 100 * abs(med - best) / ref
            rows.append({"Kategorie": cat, "Nährwert": name, "n": n, "Median": round(med, 1),
                         "Beste 10 %": round(best, 1), "Gewinn %": round(gain, 1), "unsicher": n < MIN_N})
    df = pd.DataFrame(rows)
    df["Rang"] = df.groupby("Kategorie")["Gewinn %"].rank(ascending=False, method="first").astype(int)
    df = df.sort_values(["Kategorie", "Rang"])
    out = Path(__file__).resolve().parent.parent / "data" / "hebel_tabelle.csv"
    df.to_csv(out, index=False, sep=";", decimal=",")
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
