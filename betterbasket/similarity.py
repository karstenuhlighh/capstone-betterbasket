"""Produktähnlichkeit: TF-IDF auf Produktname und Zutaten, Kosinus-Nachbarn je Gruppe.

Bewusst OHNE Nährwerte: Ähnlichkeit soll "taugt als Ersatz" messen, nicht "hat genauso viel Zucker".
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import normalize


def name_text(s: str) -> str:
    s = (s or "").lower()
    s = re.sub(r"\d+[.,]?\d*\s*(g|kg|ml|l|x|%)\b", " ", s)
    return re.sub(r"[^a-zäöüß ]", " ", s)


def zutaten_text(tags: set[str]) -> str:
    # en:whole-grain-oat-flakes -> "whole grain oat flakes", gleiche Wortteile ergeben Teil-Ähnlichkeit
    return " ".join(re.sub(r"^[a-z]{2}:", "", t).replace("-", " ") for t in tags)


class Aehnlichkeit:
    """Vektoren und Nachbarlisten für eine Gruppe."""

    def __init__(self, gruppe_df: pd.DataFrame, k: int = 30, gewicht_name: float = 1.0, gewicht_zutaten: float = 1.0):
        self.df = gruppe_df.reset_index(drop=True)
        self.v_name = TfidfVectorizer(min_df=2, sublinear_tf=True)
        self.v_zut = TfidfVectorizer(min_df=2, sublinear_tf=True)
        xn = self.v_name.fit_transform(self.df["product_name"].map(name_text))
        xz = self.v_zut.fit_transform(self.df["ingredients_tags"].map(zutaten_text))
        self.X = normalize(hstack([gewicht_name * xn, gewicht_zutaten * xz]).tocsr())
        k_eff = min(k + 1, len(self.df))
        nn = NearestNeighbors(n_neighbors=k_eff, metric="cosine").fit(self.X)
        dist, idx = nn.kneighbors(self.X)
        self.nachbarn = idx[:, 1:]            # erster Treffer ist das Produkt selbst
        self.aehnlichkeit = 1 - dist[:, 1:]
        self.pos = {c: i for i, c in enumerate(self.df["code"])}

    def sim(self, i: int, j: np.ndarray) -> np.ndarray:
        """Kosinus-Ähnlichkeit von Produkt i zu den Produkten j (Positionen)."""
        return (self.X[j] @ self.X[i].T).toarray().ravel()
