"""Cambio manuale a 5 marce a due alberi (primario con ruote fisse, secondario con ruote
folli, mozzi sincronizzatori e manicotti). Asse del primario = X, secondario parallelo.

Le ruote del secondario sono centrate sull'asse del secondario (le mette l'assieme a interasse
'center_distance'). Rapporti da data/transmissions/manual-5sp-illustrative.json (fascia D).
Porte: 'input' (primario), 'output' (secondario, nel suo sistema), 'sleeve_<k>' (manicotti).
"""
import math

import numpy as np
import trimesh
from shapely.geometry import Point

from ...core import data
from ...core.component import Component, Port
from ...core.mesh import cyl_x, concat
from ..elements.involute import ext_gear
from ..elements.helical import gear_mesh

DEFAULTS = dict(normal_module=2.5, beta_deg=25.0, width=18.0,
                x={"1": 150.0, "2": 118.0, "3": 62.0, "4": 30.0, "5": 215.0},
                hubs={"12": 134.0, "34": 46.0, "5": 196.0})


def build(gearset="manual-5sp-illustrative", **kw):
    p = {**DEFAULTS, **kw}
    v = data.values("transmissions", gearset)
    pairs = [(k, *v["gears"][k]) for k in ("1", "2", "3", "4", "5")]
    mn, B = p["normal_module"], math.radians(p["beta_deg"])
    mt = mn / math.cos(B)
    A = mt * (pairs[0][1] + pairs[0][2]) / 2
    W = p["width"]
    inp, parts = [], {}
    for n, z1, z2 in pairs:
        g1 = gear_mesh(ext_gear(z1, mt).difference(Point(0, 0).buffer(16)), z1, mt, W, p["beta_deg"], +1, x=p["x"][n], simplify=0.04, shrink=0)
        g2 = gear_mesh(ext_gear(z2, mt).difference(Point(0, 0).buffer(22)), z2, mt, W, p["beta_deg"], -1, x=p["x"][n], simplify=0.04, shrink=0)
        inp.append(g1)
        parts[f"idler_{n}"] = g2
    parts = {"input_shaft": concat(inp + [cyl_x(16, 400, 70)]), "output_shaft": cyl_x(20, 300, 105), **parts}
    for k, x in p["hubs"].items():
        parts[f"hub_{k}"] = cyl_x(30, 12, x, 22)
        parts[f"sleeve_{k}"] = concat([cyl_x(40, 16, 0, 30), cyl_x(42, 4, -5, 38), cyl_x(42, 4, 5, 38)])
    ports = {"input": Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "shaft", "primario"),
             "output": Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "shaft", "secondario, nel suo sistema")}
    for k, x in p["hubs"].items():
        ports[f"sleeve_{k}"] = Port((x, 0, 0), (1, 0, 0), (0, 1, 0), "axis", "posizione neutra del manicotto sul secondario")
    groups = {k: ("shaft" if "shaft" in k else "steel") for k in parts}
    info = dict(band="D", groups=groups, center_distance=A, ratios={n: z2 / z1 for n, z1, z2 in pairs},
                input_parts=["input_shaft"], output_parts=[k for k in parts if k != "input_shaft"],
                note="Ruote folli, mozzi e manicotti nel sistema del secondario; manicotti centrati in x=0.")
    return Component("manual_gearbox_5", parts, ports, {**p, "gearset": gearset}, info)


def preview(out_dir=-2.0, **kw):
    """Primario e secondario a interasse, per vederli o fotografarli."""
    from ...core.component import Assembly
    gb = build(**kw)
    A = gb.info["center_distance"]
    a = Assembly("manual_gearbox_preview")
    a.add("input", gb.subset("input_shaft", "gearbox.input"))
    T = trimesh.transformations.translation_matrix((0, A * math.cos(out_dir), A * math.sin(out_dir)))
    a.add("output", gb.subset(gb.info["output_parts"], "gearbox.output"), T)
    for k, x in gb.params["hubs"].items():
        a.inst["output"].comp.parts[f"sleeve_{k}"] = a.inst["output"].comp.parts[f"sleeve_{k}"].copy().apply_translation((x, 0, 0))
    return a
