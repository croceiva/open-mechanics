"""Motore a 4 cilindri in linea montato dai mattoncini: albero, 4 bielle, 4 pistoni, basamento.

Le misure vengono da data/engines/<id>.json (alesaggio, corsa, passo, biella); tutto ciò che
non è nei dati usa i valori predefiniti dei componenti.

    from openmech.cad.assemblies import engine_i4
    asm = engine_i4.build("2zr-fxe", theta=0.6)   # angolo di manovella in radianti
    asm.export("build/assemblies/engine_i4")

Per animare, pose(asm_params, theta) restituisce le matrici di ogni istanza.
"""
import numpy as np
import trimesh

from ... import data
from ...core.component import Assembly
from ...kinematics.crank_slider import piston_position, rod_angle
from ..components import piston, connecting_rod, crankshaft, engine_block

TF = trimesh.transformations


def params_from_data(engine_id="2zr-fxe"):
    v = data.values("engines", engine_id)
    fo = v.get("firing_order", [1, 3, 4, 2])
    # manovelle di un 4 in linea: cilindri 1 e 4 a 0, 2 e 3 a pi (vale per 1-3-4-2 e 1-2-4-3)
    return dict(engine=engine_id, bore=v["bore_mm"], stroke=v["stroke_mm"], pitch=v.get("bore_pitch_mm", v["bore_mm"] + 7),
                rod=v.get("rod_length_mm", 142.0), firing_order=fo, throws=(0.0, np.pi, np.pi, 0.0))


def pose(p, theta):
    """Matrici (4x4) di albero, bielle e pistoni all'angolo di manovella theta."""
    r, L = p["stroke"] / 2, p["rod"]
    out = {"crank": TF.rotation_matrix(theta, (1, 0, 0))}
    for i, t in enumerate(p["throws"]):
        x = (i - 3) * p["pitch"]
        a = theta + t
        cp = (x, r * np.cos(a), r * np.sin(a))
        out[f"rod_{i + 1}"] = TF.translation_matrix(cp) @ TF.rotation_matrix(rod_angle(a, r, L), (1, 0, 0))
        out[f"piston_{i + 1}"] = TF.translation_matrix((x, piston_position(a, r, L), 0))
    return out


def build(engine_id="2zr-fxe", theta=0.0, with_block=True, **over):
    p = {**params_from_data(engine_id), **over}
    crank = crankshaft.build(stroke=p["stroke"], pitch=p["pitch"], throws=p["throws"])
    rod = connecting_rod.build(length=p["rod"])
    pis = piston.build(bore=p["bore"])
    asm = Assembly("engine_i4", info=dict(engine=engine_id, mechanism="crank_slider",
                                          note="Pose animabili con pose(params, theta)."), params=p)
    P = pose(p, theta)
    asm.add("crank", crank, P["crank"])
    if with_block:
        asm.add("block", engine_block.build(bore=p["bore"], pitch=p["pitch"]))
    for i in range(4):
        asm.add(f"rod_{i + 1}", rod, P[f"rod_{i + 1}"])
        asm.add(f"piston_{i + 1}", pis, P[f"piston_{i + 1}"])
    asm.expose("flange", "crank", "flange")
    asm.expose("main", "crank", "main")
    return asm
