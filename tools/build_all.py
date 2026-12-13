"""Costruisce tutti i componenti e gli assiemi con i parametri predefiniti, li esporta in
build/ (GLB + manifesto JSON) e, con --thumbs, aggiorna le miniature in docs/catalog/.

    python3 tools/build_all.py [--thumbs]
"""
import importlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openmech.cad.components import COMPONENTS      # noqa: E402
from openmech.cad.assemblies import ASSEMBLIES      # noqa: E402

VIEWS = dict(piston=(70, 15, 1.0), connecting_rod=(70, 10, 1.0), crankshaft=(30, 25, 1.2), engine_block=(30, 20, 1.0),
             torsional_damper=(60, 20, 1.2), flywheel=(60, 20, 1.2), clutch=(60, 20, 1.2), gear=(60, 20, 1.2),
             planetary_gearset=(65, 20, 1.2), electric_machine=(55, 25, 1.2), manual_gearbox=(35, 25, 1.2),
             final_drive=(40, 25, 1.1), shaft=(30, 20, 1.0),
             engine_i4=(25, 12, 1.1), ths2_p410=(35, 20, 1.2), manual_drivetrain_5=(35, 20, 1.2))


def main(thumbs=False):
    out = []
    for name in COMPONENTS:
        mod = importlib.import_module(f"openmech.cad.components.{name}")
        c = mod.build()
        f = ROOT / "build" / "components" / name
        c.export(f)
        if hasattr(mod, "preview"):          # pezzi da vedere montati (satelliti, secondario, ...)
            f = ROOT / "build" / "previews" / name
            mod.preview().export(f)
        out.append((name, f))
        print("componente", name, len(c.parts), "parti,", len(c.ports), "porte")
    for name in ASSEMBLIES:
        a = importlib.import_module(f"openmech.cad.assemblies.{name}").build()
        f = ROOT / "build" / "assemblies" / name
        a.export(f)
        out.append((name, f))
        print("assieme", name, len(a.inst), "istanze")
    if thumbs:
        d = ROOT / "docs" / "catalog"
        d.mkdir(parents=True, exist_ok=True)
        for name, f in out:
            az, el, zoom = VIEWS.get(name, (35, 20, 1))
            png = Path("/tmp") / f"{name}.png"
            subprocess.run([sys.executable, str(ROOT / "tools" / "render.py"), str(f) + ".glb", str(png), "--az", str(az),
                            "--el", str(el), "--zoom", str(zoom), "--size", "960x600"], check=True, capture_output=True)
            from PIL import Image
            Image.open(png).convert("RGB").save(d / f"{name}.jpg", quality=82)
            print("miniatura", name)


if __name__ == "__main__":
    main("--thumbs" in sys.argv)
