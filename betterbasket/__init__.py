"""BetterBasket: technischer Durchstich (Prototyp).

Module:
    data        Produkte laden, bereinigen, Gruppen bilden, Duplikate zusammenfassen
    similarity  TF-IDF auf Produktname + Zutaten, Nachbarn je Gruppe
    recommend   Empfehlungsvarianten B0, B1, M1, M2
    evaluate    automatische Kennzahlen je Variante
"""
from .data import GRUPPEN, load_products
from .recommend import VARIANTEN, ZIELE, Recommender

__all__ = ["GRUPPEN", "load_products", "Recommender", "VARIANTEN", "ZIELE"]
