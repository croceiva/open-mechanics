"""Macchina elettrica a magneti permanenti interni (IPM): statore a cave, testate degli
avvolgimenti, rotore con magneti a V.

Asse X, centrata in x=0. Parti: stator, windings (fissi), rotor, magnets (rotanti).
Porte: 'axis' (asse del rotore), 'drive' e 'rear' (facce del rotore).
`length` è il pacco statorico; le testate degli avvolgimenti sporgono di `endturn_len` per lato.
Le cave hanno l'apertura `slot_opening` al traferro e si allargano fino a `slot_frac` del passo.
Valori predefiniti: MG2 della Prius 2010 (ORNL/TM-2010/253, tab. 2.7); magneti e testate fascia D.
"""
import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

from ...core.component import Component, Port
from ...core.mesh import helical_mesh

DEFAULTS = dict(stator_od=264.0, stator_id=161.9, slots=48, length=50.8, rotor_od=160.4, rotor_id=51.0, rotor_stack=50.2, poles=8,
                slot_depth=30.9, slot_opening=1.88, slot_frac=0.5, endturn_len=18.0, endturn_thick=16.0,
                magnet=(17.88, 7.16), magnet_v=0.45, magnet_depth=16.0, magnet_spread=12.0)


def build(name="motor_generator", **kw):
    p = {**DEFAULTS, **kw}
    ro, ri, L = p["stator_od"] / 2, p["stator_id"] / 2, p["length"]
    g = Point(0, 0).buffer(ro, quad_segs=96).difference(Point(0, 0).buffer(ri, quad_segs=96))
    d, o = p["slot_depth"], p["slot_opening"] / 2
    w = p["slot_frac"] * np.pi * (ri + d) / p["slots"]           # mezza larghezza in fondo alla cava
    neck = min(2.0, d / 10)
    for k in range(p["slots"]):
        sl = Polygon([(ri - 1, -o), (ri + neck, -o), (ri + 2 * neck, -0.7 * w), (ri + d, -w),
                      (ri + d, w), (ri + 2 * neck, 0.7 * w), (ri + neck, o), (ri - 1, o)])
        g = g.difference(affinity.rotate(sl, 2 * np.pi * k / p["slots"], origin=(0, 0), use_radians=True))
    stator = helical_mesh(g, L, 0, layers=1)

    def endturn(rm, thick, side):
        e = p["endturn_len"]
        prof = [(rm - thick / 2, 0), (rm + thick / 2, 0), (rm + thick / 2, 0.55 * e), (rm, e), (rm - thick / 2, 0.55 * e)]
        m = trimesh.creation.revolve(np.array(prof), sections=96)
        m.apply_transform(trimesh.transformations.rotation_matrix(side * np.pi / 2, (0, 1, 0)))
        m.apply_translation((side * L / 2, 0, 0))
        return m
    windings = trimesh.util.concatenate([endturn(ri + d / 2, min(p["endturn_thick"], 0.8 * d), s) for s in (1, -1)])

    rro, rri, Lr = p["rotor_od"] / 2, p["rotor_id"] / 2, p["rotor_stack"] or L - 2
    g = Point(0, 0).buffer(rro, quad_segs=96).difference(Point(0, 0).buffer(rri, quad_segs=48))
    mags = []
    mw, mt = p["magnet"]
    for k in range(p["poles"]):
        a = 2 * np.pi * k / p["poles"]
        for s in (1, -1):
            mg = Polygon([(-mw / 2, -mt / 2), (mw / 2, -mt / 2), (mw / 2, mt / 2), (-mw / 2, mt / 2)])
            mg = affinity.rotate(mg, s * p["magnet_v"], origin=(0, 0), use_radians=True)
            mg = affinity.translate(mg, rro - p["magnet_depth"], s * p["magnet_spread"])
            mg = affinity.rotate(mg, a, origin=(0, 0), use_radians=True)
            g = g.difference(mg.buffer(0.6))
            mags.append(mg)
    rotor = helical_mesh(g, Lr, 0, layers=1)
    magnets = helical_mesh(unary_union(mags), Lr - 2, 0, layers=1)
    parts = {"stator": stator, "windings": windings, "rotor": rotor, "magnets": magnets}
    ports = {"axis": Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "shaft", "asse del rotore"),
             "drive": Port((Lr / 2, 0, 0), (1, 0, 0), (0, 1, 0), "face"),
             "rear": Port((-Lr / 2, 0, 0), (-1, 0, 0), (0, 1, 0), "face")}
    info = dict(band="A (statore e rotore, Prius 2010), D (magneti di MG1, testate)", groups=dict(stator="lam", windings="cu", rotor="rotor", magnets="mag"),
                moving=["rotor", "magnets"], fixed=["stator", "windings"])
    return Component(name, parts, ports, p, info)
