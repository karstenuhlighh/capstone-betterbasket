"""Übersicht aller KI-Antworten in PROJEKTSTAND.md aktualisieren.

Liest die Dateiköpfe (frage, person, thema, datum, status) aller Dateien in ki-antworten/
und schreibt eine Tabelle zwischen die Markierungen
    <!-- KI-UEBERSICHT:START --> und <!-- KI-UEBERSICHT:ENDE -->
in PROJEKTSTAND.md. Alles außerhalb der Markierungen bleibt unverändert.
Dateien ohne Kopf (z. B. PDFs) werden aus dem Namen JJMMTT_Person_Thema gelesen.

Start:  uv run python scripts/ki_uebersicht.py
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ORDNER = ROOT / "ki-antworten"
ZIEL = ROOT / "PROJEKTSTAND.md"
START, ENDE = "<!-- KI-UEBERSICHT:START -->", "<!-- KI-UEBERSICHT:ENDE -->"
NAME = re.compile(r"^(\d{2})(\d{2})(\d{2})_([^_]+)_(.+)\.[a-z0-9]+$", re.I)


def kopf(pfad: Path) -> dict[str, str]:
    if pfad.suffix.lower() != ".md":
        return {}
    text = pfad.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    return {k.strip(): v.strip() for k, v in (z.split(":", 1) for z in m.group(1).splitlines() if ":" in z)}


def eintrag(pfad: Path) -> dict[str, str]:
    k = kopf(pfad)
    n = NAME.match(pfad.name)
    datum = k.get("datum") or (f"20{n.group(1)}-{n.group(2)}-{n.group(3)}" if n else "")
    person = (k.get("person") or (n.group(4) if n else "")).capitalize()
    titel = k.get("frage") or (n.group(5).replace("-", " ") if n else pfad.stem)
    return {"datum": datum, "person": person, "titel": titel, "datei": pfad.name,
            "thema": k.get("thema", "Anhang" if pfad.suffix.lower() != ".md" else ""),
            "status": k.get("status", "–")}


def tabelle(eintraege: list[dict[str, str]]) -> str:
    zeilen = ["| Datum | Person | Frage bzw. Inhalt | Thema | Status |", "|---|---|---|---|---|"]
    for e in eintraege:
        tt, mm, jj = e["datum"][8:10], e["datum"][5:7], e["datum"][:4]
        datum = f"{tt}.{mm}.{jj}" if e["datum"] else ""
        link = f"[{e['titel'].replace('|', '/')}](ki-antworten/{e['datei']})"
        zeilen.append(f"| {datum} | {e['person']} | {link} | {e['thema']} | {e['status']} |")
    stand = Counter(e["status"] for e in eintraege if e["status"] != "–")
    summe = ", ".join(f"{n} {s}" for s, n in sorted(stand.items()))
    return (f"{len(eintraege)} Dateien ({summe}). Automatisch erzeugt mit `scripts/ki_uebersicht.py`, "
            f"nicht von Hand ändern.\n\n" + "\n".join(zeilen))


def main() -> None:
    dateien = sorted(p for p in ORDNER.iterdir() if p.is_file() and p.name.lower() != "readme.md")
    eintraege = sorted((eintrag(p) for p in dateien), key=lambda e: (e["datum"], e["person"], e["datei"]))
    text = ZIEL.read_text(encoding="utf-8")
    if START not in text or ENDE not in text:
        raise SystemExit(f"Markierungen {START} / {ENDE} fehlen in {ZIEL.name}")
    vorher, rest = text.split(START, 1)
    _, nachher = rest.split(ENDE, 1)
    ZIEL.write_text(f"{vorher}{START}\n{tabelle(eintraege)}\n{ENDE}{nachher}", encoding="utf-8")
    print(f"{ZIEL.name}: {len(eintraege)} Einträge geschrieben")


if __name__ == "__main__":
    main()
