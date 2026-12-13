"""Costruisce i modelli 3D di questo progetto prendendo i pezzi dalla libreria.

    python3 projects/ibrido-toyota/models.py     (serve CadQuery: pip install -e ".[cad]")

Uscite in build/ibrido-toyota/ (fuori da git, si rigenerano in ~15 s):
- parts.gz.txt  ibrido P410 + motore, nodi con i nomi che le pagine 3D si aspettano
- conv.gz.txt   auto "normale": volano, frizione, cambio a 5 marce, differenziale
- gears.pkl     profili 2D degli ingranaggi, per le scene 2D (2d/comune.py)
- ths.json      numeri che le pagine 3D usano per montare e animare: denti, moduli, interassi,
                satelliti, posizioni assiali, raggio ruota, motore (tutti da data/)
I .gz.txt e ths.json sono copiati anche in 3d/, accanto alle pagine che li caricano.
"""
import json
import pickle
import shutil
import sys
from pathlib import Path

import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from openmech.core import data                                # noqa: E402
from openmech.core.component import shade, write_glb          # noqa: E402
from openmech.core.export import glb_to_gztxt                  # noqa: E402
from openmech.cad.elements.involute import ext_gear            # noqa: E402
from openmech.cad.engine import piston, connecting_rod, crankshaft, block, flywheel, inline4  # noqa: E402
from openmech.cad.transmission import clutch, manual_gearbox, final_drive  # noqa: E402
from openmech.cad.powertrain import ths2_p410, manual_5sp     # noqa: E402

OUT = ROOT / "build" / "ibrido-toyota"


def flat_glb(parts, name):
    sc = trimesh.Scene()
    for k, m in parts.items():
        sc.add_geometry(shade(m), node_name=k, geom_name=k)
    OUT.mkdir(parents=True, exist_ok=True)
    write_glb(sc, OUT / name)
    out = glb_to_gztxt(OUT / f"{name}.glb", OUT / f"{name}.gz.txt")
    (OUT / f"{name}.glb").unlink()
    return out


def hybrid():
    C = ths2_p410.parts()
    p = inline4.params_from_data("2zr-fxe")
    pis = piston.build(bore=p["bore"])
    blk = block.build(bore=p["bore"], pitch=p["pitch"])
    mg1, mg2 = C["mg1"].parts, C["mg2"].parts
    dmp = C["damper"].parts
    parts = dict(
        sun=C["psd"].parts["sun"], pin=C["psd"].parts["planet"], sun2=C["msr"].parts["sun"], pin2=C["msr"].parts["planet"],
        cv=C["cv"].parts["counter_driven"], fp=C["fp"].parts["final_pinion"], fr=C["fr"].parts["final_ring"],
        comp=C["compound"].parts["compound"], carrier=C["psd"].parts["carrier"], carrier2=C["msr"].parts["carrier"],
        piston=piston.legacy_mesh(pis),
        wpin=trimesh.util.concatenate([pis.parts["wrist_pin"], pis.parts["circlips"]]),
        rod=connecting_rod.build(length=p["rod"]).parts["rod"],
        crank=crankshaft.build(stroke=p["stroke"], pitch=p["pitch"]).parts["crank"],
        block=blk.parts["block"], head=blk.parts["head"], pan=blk.parts["pan"],
        damper=dmp["damper"], dsprings=dmp["springs"],
        mg1_stator=mg1["stator"], mg1_wind=mg1["windings"], mg1_rotor=mg1["rotor"], mg1_mag=mg1["magnets"],
        mg2_stator=mg2["stator"], mg2_wind=mg2["windings"], mg2_rotor=mg2["rotor"], mg2_mag=mg2["magnets"],
    )
    return flat_glb(parts, "parts"), C


def conventional():
    gb, fd, cl = manual_gearbox.build(), final_drive.build(), clutch.build()
    parts = {"g_in": gb.parts["input_shaft"], "g_out": gb.parts["output_shaft"]}
    for n in "12345":
        parts[f"g_out_{n}"] = gb.parts[f"idler_{n}"]
    for k in gb.params["hubs"]:
        parts[f"hub_{k}"] = gb.parts[f"hub_{k}"]
        parts[f"sleeve_{k}"] = gb.parts[f"sleeve_{k}"]
    parts.update(fin_p=fd.parts["pinion"], fin_r=fd.parts["ring"], diff=fd.parts["diff"],
                 flywheel=flywheel.build().parts["flywheel"],
                 cl_disc=cl.parts["disc"], cl_cover=cl.parts["cover"], cl_bearing=cl.parts["bearing"],
                 case=manual_5sp.case_hull(gb.info["center_distance"], fd.info["center_distance"]))
    return flat_glb(parts, "conv")


def gears_pkl(C):
    """Stesso formato del vecchio gears.pkl: G (profili), Z (denti), m (moduli), a1, a2."""
    meta = C["meta"]
    v, mdl = meta["v"], meta["mdl"]
    ps, rd = v["psd_teeth"], v["mg2_reducer_teeth"]
    cg, fdt = v["counter_gear_teeth"], v["final_drive_teeth"]
    G = dict(sun=C["psd"].info["_profiles"]["sun"], pin=C["psd"].info["_profiles"]["planet"], ringP=C["psd"].info["_profiles"]["ring"],
             sun2=C["msr"].info["_profiles"]["sun"], pin2=C["msr"].info["_profiles"]["planet"], ringM=C["msr"].info["_profiles"]["ring"],
             cd=ext_gear(cg["drive"], mdl["module_counter"], bore=88), cv=ext_gear(cg["driven"], mdl["module_counter"], bore=16),
             fp=ext_gear(fdt["pinion"], mdl["module_final"], bore=14), fr=ext_gear(fdt["ring"], mdl["module_final"], bore=40))
    Z = dict(s=ps["sun"], p=ps["planet"], r=ps["ring"], s2=rd["sun"], p2=rd["planet"], r2=rd["ring"],
             cd=cg["drive"], cv=cg["driven"], fp=fdt["pinion"], fr=fdt["ring"])
    D = dict(G=G, Z=Z, m=dict(m1=mdl["module_psd"], m2=mdl["module_mg2_reducer"], mc=mdl["module_counter"], mf=mdl["module_final"]),
             a1=C["psd"].params["center_distance"], a2=C["msr"].params["center_distance"])
    (OUT / "gears.pkl").write_bytes(pickle.dumps(D))


def page_numbers(C):
    """Un solo posto per i numeri delle pagine 3D: niente costanti scritte a mano nell'HTML."""
    v, mdl = C["meta"]["v"], C["meta"]["mdl"]
    ps, rd, cg, fd = v["psd_teeth"], v["mg2_reducer_teeth"], v["counter_gear_teeth"], v["final_drive_teeth"]
    X = mdl["layout_x_mm"]
    e = inline4.params_from_data("2zr-fxe")
    N = dict(
        Z=dict(s=ps["sun"], p=ps["planet"], r=ps["ring"], s2=rd["sun"], p2=rd["planet"], r2=rd["ring"],
               cd=cg["drive"], cv=cg["driven"], fp=fd["pinion"], fr=fd["ring"]),
        planets=ps["planets"], planets2=rd["planets"],
        m1=mdl["module_psd"], a1=C["psd"].params["center_distance"], m2=mdl["module_mg2_reducer"],
        a2=C["msr"].params["center_distance"], mc=mdl["module_counter"], mf=mdl["module_final"],
        X=dict(eng=X["engine"], damp=X["damper"], mg1=X["mg1"], psd=X["psd"], comp=X["compound"], msr=X["mg2_reducer"], mg2=X["mg2"]),
        wheel_radius_m=data.values("vehicles", "prius-gen3")["wheel_radius_m"], mg2_max_rpm=v["mg2_max_rpm"],
        engine=dict(bore=e["bore"], stroke=e["stroke"], rod=e["rod"], pitch=e["pitch"]))
    f = OUT / "ths.json"
    f.write_text(json.dumps(N, indent=1))
    return f


if __name__ == "__main__":
    a, C = hybrid()
    b = conventional()
    gears_pkl(C)
    for f in (a, b, page_numbers(C)):
        shutil.copy(f, HERE / "3d" / f.name)
    print("ok:", OUT)
