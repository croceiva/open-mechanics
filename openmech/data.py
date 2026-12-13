"""Lettura dei dati verificati in data/ (ogni valore ha fascia A-D e fonti)."""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def load(kind, id_):
    """Es. load('engines', '2zr-fxe'). Restituisce il JSON completo."""
    return json.loads((DATA / kind / f"{id_}.json").read_text())


def values(kind, id_):
    """Solo i valori, senza fasce e fonti: {'bore_mm': 80.5, ...}."""
    return {k: v["v"] for k, v in load(kind, id_)["values"].items()}


def sources():
    return json.loads((DATA / "sources.json").read_text())
