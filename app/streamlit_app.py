"""BetterBasket: minimale Oberfläche für den technischen Durchstich.

Start aus dem Projektordner:  uv run streamlit run app/streamlit_app.py
"""
import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from betterbasket import VARIANTEN, ZIELE, Recommender, load_products  # noqa: E402

st.set_page_config(page_title="BetterBasket", page_icon="🧺", layout="wide")

# EU-Referenzwerte (LMIV Anhang XIII) für die gemeinsame Achse der Grafik
REFERENZ = {"sugars_100g": ("Zucker", 90), "fat_100g": ("Fett", 70), "saturated_fat_100g": ("ges. Fett", 20),
            "salt_100g": ("Salz", 6), "proteins_100g": ("Protein", 50), "energy_kcal_100g": ("Energie", 2000)}


@st.cache_resource(show_spinner="Lade Produkte und baue Ähnlichkeits-Index …")
def lade():
    produkte = load_products()
    return produkte, Recommender(produkte, k=30)


@st.cache_data(show_spinner=False, ttl=24 * 3600)
def bild_url(code: str) -> str | None:
    """Frontfoto über die Open-Food-Facts-API (ein Abruf je gewähltem Produkt, wie ein Scan)."""
    try:
        r = requests.get(f"https://world.openfoodfacts.org/api/v2/product/{code}",
                         params={"fields": "image_front_url"}, timeout=5,
                         headers={"User-Agent": "BetterBasket-Capstone-Prototype/0.1"})
        return r.json().get("product", {}).get("image_front_url") if r.ok else None
    except (requests.RequestException, ValueError):
        return None


def naehrwert_grafik(reihen: dict[str, pd.Series], ziel_spalte: str) -> go.Figure:
    """Balken je Nährwert in % der Tagesreferenz je 100 g."""
    namen = [REFERENZ[c][0] + (" ◀ Ziel" if c == ziel_spalte else "") for c in REFERENZ]
    farben = {"Ausgangsprodukt": "#c2601e", "typisch in der Gruppe (Median)": "#9aa3a0", "Top-Empfehlung": "#2e8b57"}
    fig = go.Figure()
    for label, s in reihen.items():
        werte = [100 * s[c] / ref for c, (_, ref) in REFERENZ.items()]
        texte = [f"{s[c]:.0f} kcal" if c == "energy_kcal_100g" else f"{s[c]:.1f} g" for c in REFERENZ]
        fig.add_bar(y=namen, x=werte, name=label, orientation="h", marker_color=farben.get(label),
                    text=texte, textposition="outside", cliponaxis=False,
                    hovertemplate="%{y}: %{text} = %{x:.0f} % der Tagesreferenz<extra>" + label + "</extra>")
    fig.update_layout(barmode="group", height=420, margin=dict(l=10, r=40, t=10, b=10),
                      xaxis_title="% der EU-Tagesreferenz je 100 g", yaxis=dict(autorange="reversed"),
                      legend=dict(orientation="h", y=-0.2))
    return fig


produkte, rec = lade()

st.title("BetterBasket")
st.caption("Prototyp: ähnliche, aber für Dein Ziel bessere Produkte. Werte je 100 g. Keine Ernährungsberatung.")

links, rechts = st.columns([1, 2])
with links:
    gruppe = st.radio("Produktgruppe", list(produkte["gruppe"].value_counts().index), horizontal=True)
    suche = st.text_input("Produkt suchen", placeholder="z. B. Skyr, Schoko, Hafer …")
    auswahl = produkte[produkte["gruppe"] == gruppe]
    if suche:
        auswahl = auswahl[auswahl["product_name"].str.contains(suche, case=False, na=False)
                          | auswahl["marke"].str.contains(suche, case=False, na=False)]
    auswahl = auswahl.sort_values("unique_scans_n", ascending=False, na_position="last").head(200)
    if auswahl.empty:
        st.warning("Kein Produkt gefunden.")
        st.stop()
    labels = (auswahl["product_name"] + " · " + auswahl["marke"].replace("", "ohne Marke")).tolist()
    code = auswahl["code"].iloc[st.selectbox("Ausgangsprodukt", range(len(labels)), format_func=lambda i: labels[i])]
    ziel = st.selectbox("Dein Ziel", list(ZIELE))
    variante = st.selectbox("Variante", list(VARIANTEN), index=3, format_func=lambda v: f"{v} · {VARIANTEN[v]}")

    q = rec.produkt(code)
    st.subheader("Ausgangsprodukt")
    st.write(f"**{q['product_name']}** · {q['marke'] or 'ohne Marke'}")
    url = bild_url(code)
    if url:
        st.image(url, width=200, caption="Foto: Open Food Facts, CC-BY-SA")
    else:
        st.caption("Kein Foto verfügbar.")
    st.dataframe(pd.DataFrame({
        "Zucker g": [q["sugars_100g"]], "Protein g": [q["proteins_100g"]], "Fett g": [q["fat_100g"]],
        "ges. Fett g": [q["saturated_fat_100g"]], "Salz g": [q["salt_100g"]], "kcal": [q["energy_kcal_100g"]],
        "Nutri-Score": [(q["nutriscore_grade"] or "–").upper()],
    }).round(1), hide_index=True)

with rechts:
    e = rec.empfehle(code, ziel, variante, n=5)
    st.subheader(f"Empfehlungen · {VARIANTEN[variante]}")
    if e.schon_gut:
        st.success(f"Deine Wahl ist für „{ziel}“ schon gut: Unter den ähnlichen Produkten ist keins mindestens 10 % besser.")
    elif e.empfehlungen.empty:
        st.info("Keine Empfehlung möglich (z. B. kein Nutri-Score beim Ausgangsprodukt).")
    else:
        t = e.empfehlungen
        st.dataframe(pd.DataFrame({
            "Produkt": t["product_name"], "Marke": t["marke"],
            "Zucker g": t["sugars_100g"], "Protein g": t["proteins_100g"], "Fett g": t["fat_100g"],
            "Salz g": t["salt_100g"], "kcal": t["energy_kcal_100g"],
            "Ähnlichkeit": t["aehnlichkeit"], "Warum": t["warum"],
        }).round(2), hide_index=True, width="stretch")
        if (t["kollateral"] != "").any():
            st.warning("„Achtung“ heißt: Ein anderer Wert ist deutlich schlechter als beim Ausgangsprodukt.")

    st.subheader("Nährwerte im Vergleich")
    reihen = {"Ausgangsprodukt": q,
              "typisch in der Gruppe (Median)": produkte.loc[produkte["gruppe"] == gruppe, list(REFERENZ)].median()}
    if not e.empfehlungen.empty:
        reihen["Top-Empfehlung"] = e.empfehlungen.iloc[0]
    st.plotly_chart(naehrwert_grafik(reihen, ZIELE[ziel][0]), width="stretch")
    st.caption("Balkenlänge = Anteil an der EU-Tagesreferenz je 100 g (Zucker 90 g, Fett 70 g, ges. Fett 20 g, "
               "Salz 6 g, Protein 50 g, Energie 2.000 kcal). Beschriftung = echter Wert je 100 g.")
    with st.expander("Wie funktionieren die Varianten?"):
        st.markdown(
            "- **B0 Nutri-Score:** gleiche Gruppe, besserer Nutri-Score, Ziel wird ignoriert\n"
            "- **B1 nur Ziel:** gleiche Gruppe, bester Zielwert, Ähnlichkeit wird ignoriert\n"
            "- **M1 nur Ähnlichkeit:** ähnlichste Produkte (Name + Zutaten), Ziel wird ignoriert\n"
            "- **M2 Hybrid:** unter den 30 ähnlichsten die, die beim Ziel mindestens 10 % besser sind"
        )

st.divider()
st.caption("Contains data from Open Food Facts, available under the Open Database License (ODbL).")
