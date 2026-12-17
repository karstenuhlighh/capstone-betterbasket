# Prototyp starten

Der Prototyp ist eine kleine Streamlit-App. Du wählst ein Produkt (Müsli, Joghurt oder Riegel), ein Ziel (z. B. „weniger Zucker“) und eine Variante. Die App zeigt Produktfoto, Nährwert-Grafik und bis zu fünf Empfehlungen mit Begründung.

Alles Nötige liegt im Repo, auch die Datendatei `data/off_de.parquet`.

## Voraussetzungen

- Repo ist geklont
- `uv` ist installiert (kennen wir aus dem Kurs)

## Schritte

1. **Stand aktualisieren** (im Repo-Ordner):

   ```powershell
   git pull
   ```

   Wer seit der Bereinigung der Historie nicht mehr gepullt hat, nimmt stattdessen:

   ```powershell
   git fetch origin
   git reset --hard origin/main
   ```

   Achtung: `reset --hard` verwirft lokale Änderungen, die noch nicht gepusht sind. Vorher sichern.

2. **Pakete installieren:**

   ```powershell
   uv sync
   ```

3. **App starten:**

   ```powershell
   uv run streamlit run app/streamlit_app.py
   ```

4. **Im Browser öffnen:** http://localhost:8501

Beenden mit `Strg + C` im Terminal.

## Wo was liegt

| Ordner / Datei | Inhalt |
|---|---|
| `app/streamlit_app.py` | Oberfläche |
| `betterbasket/data.py` | Daten laden, Gruppen bilden, unplausible Werte und Dubletten entfernen |
| `betterbasket/similarity.py` | Ähnliche Produkte finden (TF-IDF auf Name und Zutaten) |
| `betterbasket/recommend.py` | Varianten B0, B1, M1, M2 und Sortierung nach Ziel |
| `betterbasket/evaluate.py` | Automatische Bewertung der Varianten |
| `notebooks/karsten_mvp_durchstich.ipynb` | Variantenvergleich und Fazit |

## Hinweise

- Der erste Start dauert etwas, weil die Daten geladen und die Ähnlichkeiten berechnet werden. Die App braucht dabei bis zu 1,5 GB Arbeitsspeicher.
- Produktfotos werden live von Open Food Facts geladen. Ohne Internet fehlt nur das Foto, der Rest funktioniert.
