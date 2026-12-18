"""Justus' Filterkette (04_eda_justus.ipynb) auf erweiterter Datenmenge nachgespielt.

Vergleich: bisher (als Deutschland markiert) gegen + Österreich/Schweiz gegen + deutsche EAN (400 bis 440).
Ergebnis (18.12.2026): am Ende rund 92.700 -> 113.500 -> 135.100 Produkte (+46 %),
siehe ki-antworten/261218_Karsten_B1-B2-Machbarkeit.md, Abschnitt "Nebenbefunde zu den Daten".
Der Schritt "verlässlicher englischer Kategorie-Tag" ist nur angenähert (Tag mit en:, nur ASCII, mindestens 30 Produkte).

Braucht den Rohexport data/raw/food.parquet (nicht im Repo, siehe data/README.md).
Aufruf aus dem Projektordner:  uv run python eda/karsten_filterkette_at_ch.py
"""
import duckdb, pandas as pd, numpy as np, re
from collections import Counter
con=duckdb.connect()
def nut(n): return f"list_filter(nutriments, lambda x: x.name='{n}')[1].\"100g\""
def txt(c): return f"coalesce(list_filter({c}, lambda x: x.lang='de')[1].text, list_filter({c}, lambda x: x.lang='main')[1].text, {c}[1].text)"
N={"energy-kcal":"e","sugars":"zu","proteins":"ei","fat":"fe","salt":"sa","carbohydrates":"kh","saturated-fat":"gf","fiber":"fi"}
cols=", ".join(f"{nut(k)} AS {v}" for k,v in N.items())
d=con.sql(f"""SELECT code, {txt('product_name')} name, {txt('ingredients_text')} zut, categories_tags cats,
  list_contains(countries_tags,'en:germany') de,
  (list_contains(countries_tags,'en:austria') OR list_contains(countries_tags,'en:switzerland')) atch,
  (length(code)=13 AND substr(code,1,3) BETWEEN '400' AND '440') eande, {cols}
  FROM 'data/raw/food.parquet'
  WHERE list_contains(countries_tags,'en:germany') OR list_contains(countries_tags,'en:austria')
     OR list_contains(countries_tags,'en:switzerland') OR (length(code)=13 AND substr(code,1,3) BETWEEN '400' AND '440')""").df()
for c in ["de","atch","eande"]: d[c]=d[c].fillna(False).astype(bool)
d["cats"]=d.cats.apply(lambda c: list(c) if isinstance(c,(list,np.ndarray)) else [])
def funnel(x):
    out=[("Rohdaten",len(x))]
    x=x[x.name.fillna("").str.strip().str.len()>0]; out.append(("Produktname vorhanden",len(x)))
    x=x[x[["e","zu","ei","fe","sa"]].notna().all(axis=1)]; out.append(("Kernwerte vollständig",len(x)))
    x=x[x.cats.apply(lambda c: len(c)>0)]; out.append(("Kategorie-Tags vorhanden",len(x)))
    x=x[x.zut.fillna("").str.strip().str.len()>0]; out.append(("Zutaten vorhanden",len(x)))
    x=x[x.e.between(0,900)]; out.append(("Energie 0 bis 900 kcal",len(x)))
    g=["zu","ei","fe","sa","kh","gf","fi"]
    ok=np.ones(len(x),bool)
    for c in g: ok&=x[c].isna().values | x[c].between(0,100).values
    x=x[ok]; out.append(("Gramm-Werte 0 bis 100",len(x)))
    x=x[x.kh.isna() | (x.zu<=x.kh)]; out.append(("Zucker ≤ Kohlenhydrate",len(x)))
    x=x[x.gf.isna() | (x.gf<=x.fe)]; out.append(("gesättigte Fette ≤ Fett",len(x)))
    x=x[(x.fe+x.kh.fillna(0)+x.ei)<=105]; out.append(("Fett + KH + Eiweiß ≤ 105 g",len(x)))
    cnt=Counter(t for c in x.cats for t in c)
    good={t for t,n in cnt.items() if n>=30 and t.startswith("en:") and t.isascii()}
    x=x[x.cats.apply(lambda c: any(t in good for t in c))]; out.append(("verlässlicher englischer Kategorie-Tag (angenähert)",len(x)))
    x=x[~x.cats.apply(lambda c: "en:alcoholic-beverages" in c)]; out.append(("ohne alkoholische Getränke",len(x)))
    return pd.Series(dict(out))
t=pd.DataFrame({"bisher (DE)":funnel(d[d.de]),
                "+ AT/CH":funnel(d[d.de|d.atch]),
                "+ AT/CH + EAN-DE":funnel(d)})
t["Zuwachs"]=t["+ AT/CH + EAN-DE"]-t["bisher (DE)"]
t["Zuwachs %"]=(t["Zuwachs"]/t["bisher (DE)"]*100).round(0)
print(t.to_string())
print("Überschneidung AT/CH & EAN-DE (ohne DE):",(~d.de & d.atch & d.eande).sum())
