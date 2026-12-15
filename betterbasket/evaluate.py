"""Automatische Kennzahlen je Variante, ohne Handbewertung.

Je Ausgangsprodukt, Ziel und Variante:
- abgedeckt:           mindestens eine Empfehlung
- trefferquote:        Anteil der Empfehlungen, die das Ziel spürbar verbessern
- verbesserung_pct:    mittlere relative Verbesserung beim Ziel (positiv = besser)
- aehnlichkeit:        mittlere Kosinus-Ähnlichkeit zur Quelle (TF-IDF Name + Zutaten)
- kollateral:          Anteil der Empfehlungen mit deutlich verschlechtertem Nebenwert

Grenze: Die Ähnlichkeit wird mit denselben Vektoren gemessen, die M1 und M2 benutzen.
M1 ist damit per Konstruktion am ähnlichsten. Ob "ähnlich" auch "taugt als Ersatz" heißt,
klärt erst die Handbewertung.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .recommend import VARIANTEN, ZIELE, Recommender


def evaluiere(rec: Recommender, n_je_gruppe: int = 200, ziele=None, varianten=None, seed: int = 42) -> pd.DataFrame:
    ziele = ziele or list(ZIELE)
    varianten = varianten or list(VARIANTEN)
    rng = np.random.default_rng(seed)
    zeilen = []
    for g, a in rec.gruppen.items():
        codes = a.df["code"].to_numpy()
        stichprobe = rng.choice(codes, size=min(n_je_gruppe, len(codes)), replace=False)
        for code in stichprobe:
            for ziel in ziele:
                for v in varianten:
                    e = rec.empfehle(code, ziel, v)
                    emp = e.empfehlungen
                    _, richtung = ZIELE[ziel]
                    zeilen.append({
                        "gruppe": g, "code": code, "ziel": ziel, "variante": v,
                        "abgedeckt": len(emp) > 0,
                        "schon_gut": e.schon_gut,
                        "trefferquote": emp["verbessert"].mean() if len(emp) else np.nan,
                        "verbesserung_pct": (richtung * emp["ziel_aenderung_pct"]).mean() if len(emp) else np.nan,
                        "aehnlichkeit": emp["aehnlichkeit"].mean() if len(emp) else np.nan,
                        "kollateral": (emp["kollateral"] != "").mean() if len(emp) else np.nan,
                    })
    return pd.DataFrame(zeilen)


def zusammenfassung(ev: pd.DataFrame, nach=("variante",)) -> pd.DataFrame:
    t = ev.groupby(list(nach)).agg(
        abgedeckt=("abgedeckt", "mean"),
        trefferquote=("trefferquote", "mean"),
        verbesserung_pct=("verbesserung_pct", "median"),
        aehnlichkeit=("aehnlichkeit", "mean"),
        kollateral=("kollateral", "mean"),
    )
    for c in ["abgedeckt", "trefferquote", "kollateral"]:
        t[c] = (100 * t[c]).round(0)
    t["verbesserung_pct"] = t["verbesserung_pct"].round(0)
    t["aehnlichkeit"] = t["aehnlichkeit"].round(2)
    return t.rename(columns={"abgedeckt": "abgedeckt %", "trefferquote": "Treffer %", "verbesserung_pct": "Verbesserung % (Median)",
                             "aehnlichkeit": "Ähnlichkeit", "kollateral": "Kollateral %"})
