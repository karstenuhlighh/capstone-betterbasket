"""Produkte laden und für den Recommender vorbereiten.

Regeln (alle aus der EDA, bewusst einfach und offen):
- Gruppen: Riegel (Müsli- und Protein-Riegel), Joghurt (ohne Trinkjoghurt), Müsli.
  Ein Produkt in mehreren Gruppen landet in der ersten passenden (Reihenfolge wie GRUPPEN).
- vollständig: Name, 7 Kern-Nährwerte, Zutatenliste
- plausibel: Werte 0..100 g (Energie 0..900 kcal), Zucker <= KH, ges. Fett <= Fett,
  Energie passt grob zu den Makros, nicht als veraltet markiert
- je Gruppe: offensichtliche Fehlkategorisierung raus (z. B. Joghurt mit > 15 g Protein)
- Duplikate: gleiche Marke + gleicher normalisierter Name -> das vollständigste Produkt bleibt
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data" / "off_de.parquet"

GRUPPEN = {
    "Riegel": {"en:cereal-bars", "en:protein-bars"},
    "Joghurt": {"en:yogurts"},
    "Müsli": {"en:mueslis"},
}
TRINKJOGHURT = {"en:yogurt-drinks", "en:dairy-drinks", "en:fermented-milk-drinks", "en:beverages"}

KERN = ["energy_kcal_100g", "fat_100g", "saturated_fat_100g", "carbohydrates_100g",
        "sugars_100g", "proteins_100g", "salt_100g"]

# grobe Obergrenzen je Gruppe gegen Fehlkategorisierung (offen, anpassbar)
GRENZEN = {
    "Joghurt": {"proteins_100g": 15, "energy_kcal_100g": 250},
    "Müsli": {"proteins_100g": 35},
    "Riegel": {},
}

SPALTEN = ["code", "product_name", "brands", "quantity", "categories_tags", "ingredients_tags",
           "ingredients_analysis_tags", "allergens_tags", "labels_tags", "nutriscore_grade",
           "nutriscore_score", "completeness", "unique_scans_n", "obsolete", "fiber_100g"] + KERN


def _norm(s: str | None) -> str:
    s = (s or "").lower()
    s = re.sub(r"\d+[.,]?\d*\s*(g|kg|ml|l|x|stück|st)\b", " ", s)
    s = re.sub(r"[^a-zäöüß0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _gruppe(tags: set[str]) -> str | None:
    for name, gtags in GRUPPEN.items():
        if tags & gtags:
            if name == "Joghurt" and tags & TRINKJOGHURT:
                return None
            return name
    return None


def _plausibel(d: pd.DataFrame) -> pd.Series:
    m = d[KERN].notna().all(axis=1)
    m &= d["product_name"].fillna("").str.strip().str.len() >= 3
    m &= d["ingredients_tags"].str.len() > 0
    for c in KERN:
        m &= d[c].between(0, 900 if c == "energy_kcal_100g" else 100)
    m &= d["sugars_100g"] <= d["carbohydrates_100g"] + 0.5
    m &= d["saturated_fat_100g"] <= d["fat_100g"] + 0.5
    makro = 4 * d["carbohydrates_100g"] + 4 * d["proteins_100g"] + 9 * d["fat_100g"]
    m &= (d["energy_kcal_100g"] - makro).abs() <= np.maximum(15, 0.25 * d["energy_kcal_100g"])
    m &= ~d["obsolete"].fillna(False).astype(bool)
    return m


def load_products(path: Path | str = DATA, protokoll: bool = False) -> pd.DataFrame:
    """Bereinigte Produkte der MVP-Gruppen, eine Zeile je Produkt (nach Duplikat-Zusammenfassung)."""
    d = pd.read_parquet(path, columns=SPALTEN)
    for c in ["categories_tags", "ingredients_tags", "ingredients_analysis_tags", "allergens_tags", "labels_tags"]:
        d[c] = d[c].apply(lambda x: set(x) if x is not None else set())

    log = {}
    d["gruppe"] = d["categories_tags"].apply(_gruppe)
    d = d[d["gruppe"].notna()]
    log["in MVP-Gruppen (ohne Trinkjoghurt)"] = len(d)
    d = d[_plausibel(d)]
    log["vollständig + plausibel"] = len(d)

    raus = pd.Series(False, index=d.index)
    for g, grenzen in GRENZEN.items():
        for c, hi in grenzen.items():
            raus |= (d["gruppe"] == g) & (d[c] > hi)
    d = d[~raus]
    log["nach Gruppen-Grenzen"] = len(d)

    d = d.copy()
    d["marke"] = d["brands"].fillna("").str.split(",").str[0].str.strip()
    d["schluessel"] = d["gruppe"] + "|" + d["marke"].map(_norm) + "|" + d["product_name"].map(_norm)
    d["n_barcodes"] = d.groupby("schluessel")["code"].transform("size")
    d = (d.sort_values(["completeness", "unique_scans_n"], ascending=False, na_position="last")
           .drop_duplicates("schluessel"))
    log["nach Duplikat-Zusammenfassung"] = len(d)

    d = d.reset_index(drop=True)
    if protokoll:
        for k, v in log.items():
            print(f"{k:<40} {v:>7,}")
        print(d["gruppe"].value_counts().to_string())
    return d
