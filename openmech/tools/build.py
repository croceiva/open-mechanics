"""Costruisce tutti i pezzi di openmech/cad con i parametri predefiniti e li esporta in
build/cad/<strato>/<pezzo>.glb (+ manifesto JSON con porte e parametri), più l'indice
build/cad/catalog.json letto da openmech/viewer/catalog.html.

    python3 -m openmech.tools.build            # tutto
    python3 -m openmech.tools.build engine     # solo i pezzi il cui nome contiene "engine"

I pezzi del motore richiedono CadQuery (pip install -e ".[cad]"): senza, vengono saltati.
"""
import importlib
import json
import sys
from pathlib import Path

from openmech.cad import PARTS

ROOT = Path(__file__).resolve().parents[2]


def summary(mod):
    """Prima frase della docstring del modulo, su una riga."""
    doc = " ".join((mod.__doc__ or "").strip().split("\n\n")[0].split())
    return doc.split(". ")[0].rstrip(".") + "."


def main(filt=""):
    index = []
    for key in PARTS:
        if filt not in key:
            continue
        try:
            mod = importlib.import_module("openmech.cad." + key.replace("/", "."))
            obj = mod.build()
        except ModuleNotFoundError as e:
            if e.name != "cadquery":
                raise
            print(f"saltato {key}: serve CadQuery")
            continue
        obj.export(ROOT / "build" / "cad" / key)
        entry = dict(key=key, layer=key.split("/")[0], name=key.split("/")[1], text=summary(mod))
        if hasattr(mod, "preview"):          # pezzi da vedere montati (satelliti, secondario, ...)
            mod.preview().export(ROOT / "build" / "cad" / (key + "_preview"))
            entry["preview"] = key + "_preview"
        index.append(entry)
        n = f"{len(obj.inst)} istanze" if hasattr(obj, "inst") else f"{len(obj.parts)} parti, {len(obj.ports)} porte"
        print(key, n)
    if not filt:
        (ROOT / "build" / "cad" / "catalog.json").write_text(json.dumps(index, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
