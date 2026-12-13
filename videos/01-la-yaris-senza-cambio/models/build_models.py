"""Costruisce i modelli usati dalle pagine 3D del video 01, prendendo i pezzi dalla libreria.

Uscite (in questa cartella):
- parts.gz.txt  trasmissione ibrida P410 + motore, nodi con i nomi che si aspettano
                pages/vista.html, pages/pannello.html e film/film.html
- conv.gz.txt   motore classico: volano, frizione, cambio a 5 marce, differenziale
- gears.pkl     profili 2D degli ingranaggi per le scene 2D (scenes/ripartitore.py, viz.py)
e ne copia i .gz.txt accanto alle pagine (pages/, film/), dove le pagine li cercano.

    python3 videos/01-la-yaris-senza-cambio/models/build_models.py
"""
import pickle
import shutil
import sys
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

from openmech.core.component import shade, write_glb          # noqa: E402
from openmech.core.export import glb_to_gztxt                  # noqa: E402
from openmech.cad.components import (piston, connecting_rod, crankshaft, engine_block, torsional_damper,  # noqa: E402
                                     flywheel, clutch, manual_gearbox, final_drive)
from openmech.cad.assemblies import ths2_p410, manual_drivetrain_5, engine_i4  # noqa: E402


def flat_glb(parts, name):
    sc = trimesh.Scene()
    for k, m in parts.items():
        sc.add_geometry(shade(m), node_name=k, geom_name=k)
    write_glb(sc, HERE / name)
    out = glb_to_gztxt(HERE / f"{name}.glb", HERE / f"{name}.gz.txt")
    (HERE / f"{name}.glb").unlink()
    return out


def hybrid():
    C = ths2_p410.parts()
    p = engine_i4.params_from_data("2zr-fxe")
    pis = piston.build(bore=p["bore"])
    blk = engine_block.build(bore=p["bore"], pitch=p["pitch"])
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
                 case=manual_drivetrain_5.case_hull(gb.info["center_distance"], fd.info["center_distance"]))
    return flat_glb(parts, "conv")


def gears_pkl(C):
    """Stesso formato del vecchio gears.pkl: G (profili), Z (denti), m (moduli), a1, a2."""
    meta = C["meta"]
    v, mdl = meta["v"], meta["mdl"]
    from openmech.gears import ext_gear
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
    (HERE / "gears.pkl").write_bytes(pickle.dumps(D))


if __name__ == "__main__":
    a, C = hybrid()
    b = conventional()
    gears_pkl(C)
    for f in (a, b):
        for dst in (HERE.parent / "pages", HERE.parent / "film"):
            shutil.copy(f, dst / f.name)
    print("ok:", a.name, b.name, "gears.pkl")
