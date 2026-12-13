"""Basamento con canne, testata con coperchio punterie, coppa dell'olio (forme semplificate,
pensate per essere mostrate semitrasparenti).

Sistema locale: come l'albero a gomiti (asse di banco lungo X, origine sull'ultimo cilindro).
"""
from ...core.component import Component, Port
from ...core.mesh import cq_cyl_x, cq_cyl_y, cq_box, cq_to_mesh

DEFAULTS = dict(cylinders=4, pitch=87.5, bore=80.5, deck=235.0, main_d=54.0,
                head_h=70.0, cover_h=60.0, pan_depth=90.0, width=190.0, spark_d=22.0, valve_d=8.0)


def build(**kw):
    import cadquery as cq
    p = {**DEFAULTS, **kw}
    n, P = p["cylinders"], p["pitch"]
    cx = [(i - (n - 1)) * P for i in range(n)]
    L = n * P + 40
    X0 = (cx[0] + cx[-1]) / 2
    D = p["deck"]
    blk = cq.Workplane().add(cq_box(L, D + 65, p["width"], (X0, (D - 65) / 2, 0))).edges("|X").fillet(18).val()
    blk = blk.cut(cq_box(L - 24, 170, 150, (X0, -10, 0)))
    for x in cx:
        blk = blk.cut(cq_cyl_y(p["bore"] / 2, 200, 40, x=x))
    for x in [cx[0] - P / 2] + [c + P / 2 for c in cx]:
        blk = blk.cut(cq_cyl_x(p["main_d"] / 2, 14, x - 7))
    hd = cq.Workplane().add(cq_box(L, p["head_h"], p["width"] + 10, (X0, D + p["head_h"] / 2, 0))).edges("|X").fillet(10).val()
    cov = cq.Workplane().add(cq_box(L, p["cover_h"], p["width"] - 10, (X0, D + p["head_h"] + p["cover_h"] / 2 - 5, 0))).edges("|X").fillet(25).val()
    hd = hd.fuse(cov)
    for x in cx:
        hd = hd.cut(cq_cyl_y(p["spark_d"] / 2, 90, D + 45, x=x))
        for s in (1, -1):
            hd = hd.cut(cq_cyl_y(p["valve_d"] / 2, 90, D + 45, x=x + s * 22))
    pan = cq.Workplane().add(cq_box(L - 10, p["pan_depth"], p["width"] - 20, (X0, -65 - p["pan_depth"] / 2, 0))).edges("|X").fillet(20).faces("+Y").shell(-3).val()
    parts = {"block": cq_to_mesh(blk, 0.4), "head": cq_to_mesh(hd, 0.4), "pan": cq_to_mesh(pan, 0.4)}
    ports = {"main": Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "bore", "asse di banco: coincide con 'main' dell'albero"),
             "deck": Port((X0, D, 0), (0, 1, 0), (0, 0, 1), "face", "piano di appoggio della testata")}
    for i, x in enumerate(cx):
        ports[f"cylinder_{i + 1}"] = Port((x, 0, 0), (0, 1, 0), (0, 0, 1), "axis", f"asse del cilindro {i + 1}")
    info = dict(band="D", groups=dict(block="housing", head="housing", pan="housing"),
                note="Involucri semplificati, da mostrare trasparenti.")
    return Component("engine_block", parts, ports, p, info)
