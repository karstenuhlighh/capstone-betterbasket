"""Empfehlungsvarianten mit gleicher Schnittstelle.

B0  Nutri-Score:      gleiche Gruppe, sortiert nach besserem Nutri-Score (ignoriert das Nutzerziel)
B1  nur Ziel:         gleiche Gruppe, sortiert nach dem Zielwert (ignoriert Ähnlichkeit)
M1  nur Ähnlichkeit:  die ähnlichsten Produkte (ignoriert das Ziel)
M2  Hybrid:           unter den k ähnlichsten die, die beim Ziel spürbar besser sind; sortiert nach Zielwert

Regeln für alle Varianten:
- "spürbar besser" = mindestens MIN_VERBESSERUNG relativ besser beim Ziel (nur B1 und M2 filtern darauf)
- Kollateralschaden = ein anderer Wert wird deutlich schlechter (Schwellen in KOLLATERAL)
- Ergebnis "schon gut": M2/B1 finden keinen Kandidaten, der spürbar besser ist
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .similarity import Aehnlichkeit

# Ziel: (Spalte, Richtung)  -1 = weniger ist besser, +1 = mehr ist besser
ZIELE = {
    "weniger Zucker": ("sugars_100g", -1),
    "mehr Protein": ("proteins_100g", +1),
    "weniger Fett": ("fat_100g", -1),
    "weniger gesättigte Fette": ("saturated_fat_100g", -1),
    "weniger Salz": ("salt_100g", -1),
    "weniger Kalorien": ("energy_kcal_100g", -1),
}
VARIANTEN = {"B0": "Nutri-Score", "B1": "nur Ziel", "M1": "nur Ähnlichkeit", "M2": "Hybrid"}

MIN_VERBESSERUNG = 0.10
# Spalte: (Richtung, relative Schwelle, absolute Mindeständerung)
KOLLATERAL = {
    "sugars_100g": (-1, 0.5, 2.0),
    "saturated_fat_100g": (-1, 0.5, 1.0),
    "salt_100g": (-1, 0.5, 0.2),
    "energy_kcal_100g": (-1, 0.25, 40.0),
    "proteins_100g": (+1, 0.3, 2.0),
}
KURZ = {"sugars_100g": "Zucker", "proteins_100g": "Protein", "fat_100g": "Fett", "saturated_fat_100g": "ges. Fett",
        "salt_100g": "Salz", "energy_kcal_100g": "kcal"}


def verbesserung(quelle: float, wert: np.ndarray, richtung: int) -> np.ndarray:
    """Relative Verbesserung beim Ziel (positiv = besser). Bei Quelle 0 und 'weniger' gibt es keine Verbesserung."""
    basis = max(abs(quelle), 1e-9)
    return richtung * (wert - quelle) / basis


def kollateral(quelle: pd.Series, kand: pd.DataFrame, ziel_spalte: str) -> pd.Series:
    """Text mit deutlich verschlechterten Nebenwerten je Kandidat ('' = keiner)."""
    hinweise = pd.Series("", index=kand.index)
    for c, (richtung, rel, absol) in KOLLATERAL.items():
        if c == ziel_spalte:
            continue
        diff = (kand[c] - quelle[c]) * (-richtung)          # positiv = schlechter
        schlecht = (diff >= absol) & (diff >= rel * max(abs(quelle[c]), 1e-9))
        hinweise[schlecht] += np.where(hinweise[schlecht] == "", "", ", ") + KURZ[c] + np.where(richtung < 0, " +", " −") + \
            (100 * diff[schlecht] / max(abs(quelle[c]), 1e-9)).round(0).astype(int).astype(str) + " %"
    return hinweise


@dataclass
class Ergebnis:
    quelle: pd.Series
    empfehlungen: pd.DataFrame
    schon_gut: bool
    variante: str
    ziel: str


class Recommender:
    def __init__(self, produkte: pd.DataFrame, k: int = 30):
        self.k = k
        self.gruppen = {g: Aehnlichkeit(d, k=k) for g, d in produkte.groupby("gruppe")}
        self.wo = {c: g for g, a in self.gruppen.items() for c in a.df["code"]}

    def produkt(self, code: str) -> pd.Series:
        a = self.gruppen[self.wo[code]]
        return a.df.iloc[a.pos[code]]

    def empfehle(self, code: str, ziel: str = "weniger Zucker", variante: str = "M2", n: int = 5) -> Ergebnis:
        a = self.gruppen[self.wo[code]]
        i = a.pos[code]
        quelle = a.df.iloc[i]
        spalte, richtung = ZIELE[ziel]
        alle = np.array([j for j in range(len(a.df)) if j != i])

        if variante == "M1":
            idx = a.nachbarn[i][:n]
        elif variante == "M2":
            kand = a.nachbarn[i]
            v = verbesserung(quelle[spalte], a.df[spalte].to_numpy()[kand], richtung)
            kand = kand[v >= MIN_VERBESSERUNG]
            idx = kand[np.argsort(-richtung * a.df[spalte].to_numpy()[kand], kind="stable")][:n]
        elif variante == "B1":
            v = verbesserung(quelle[spalte], a.df[spalte].to_numpy()[alle], richtung)
            kand = alle[v >= MIN_VERBESSERUNG]
            idx = kand[np.argsort(-richtung * a.df[spalte].to_numpy()[kand], kind="stable")][:n]
        elif variante == "B0":
            ns = a.df["nutriscore_score"].to_numpy(dtype=float)
            if np.isnan(ns[i]):
                idx = np.array([], dtype=int)
            else:
                kand = alle[ns[alle] < ns[i]]
                idx = kand[np.argsort(ns[kand], kind="stable")][:n]
        else:
            raise ValueError(f"unbekannte Variante {variante}")

        emp = a.df.iloc[idx].copy()
        emp["aehnlichkeit"] = a.sim(i, idx) if len(idx) else []
        emp["ziel_wert"] = emp[spalte]
        emp["ziel_aenderung_pct"] = 100 * (emp[spalte] - quelle[spalte]) / max(abs(quelle[spalte]), 1e-9)
        emp["verbessert"] = verbesserung(quelle[spalte], emp[spalte].to_numpy(), richtung) >= MIN_VERBESSERUNG
        emp["kollateral"] = kollateral(quelle, emp, spalte) if len(emp) else []
        emp["warum"] = [
            f"{KURZ[spalte]} {z:+.0f} %, Ähnlichkeit {s:.2f}" + (f", Achtung: {k}" if k else "")
            for z, s, k in zip(emp["ziel_aenderung_pct"], emp["aehnlichkeit"], emp["kollateral"])
        ]
        schon_gut = variante in ("M2", "B1") and len(emp) == 0
        return Ergebnis(quelle, emp.reset_index(drop=True), schon_gut, variante, ziel)
