"""Albero a gomiti in linea, n cilindri, parametrico.

Sistema locale: asse di banco lungo X; origine sull'asse, nel piano del cilindro più vicino
alla flangia di uscita (l'ultimo); gli altri cilindri stanno a x negativi, a passo 'pitch'.
Angolo 0 = perno in alto (+Y), angoli da +Y verso +Z.

Porte: 'main' (asse di banco), 'flange' (uscita verso volano/smorzatore), 'nose' (lato
distribuzione), 'crankpin_<i>' (perno del cilindro i, con angolo di manovella 0).

Valori predefiniti: 2ZR-FXE, corsa 88,3 mm (fascia A), manovelle a 0, π, π, 0
(accensione 1-3-4-2). Diametri di perni e contrappesi plausibili (fascia D).
"""
import numpy as np
from shapely.geometry import Point, Polygon

from ...core.component import Component, Port
from ...core.mesh import cq_cyl_x, cq_to_mesh, cq_yz_extrude

DEFAULTS = dict(
    cylinders=4, pitch=87.5, stroke=88.3,
    throws=(0.0, np.pi, np.pi, 0.0),
    main_d=50.0, main_w=32.0, pin_d=44.0, pin_w=26.0,
    web_t=14.0, web_r=(30.0, 29.0), counterweight_r=72.0, counterweight_span=0.95,
    flange_d=84.0, flange_w=14.0, nose_len=30.0, nose_d=50.0,
)


def cyl_x_positions(p):
    n = p["cylinders"]
    return [(i - (n - 1)) * p["pitch"] for i in range(n)]


def build(**kw):
    import cadquery as cq
    p = {**DEFAULTS, **kw}
    P, RC = p["pitch"], p["stroke"] / 2
    cx = cyl_x_positions(p)
    rm, wm = p["main_d"] / 2, p["main_w"]
    crank = cq_cyl_x(p["nose_d"] / 2, p["nose_len"], cx[0] - P / 2 - 45)
    mains = [cx[0] - P / 2] + [c + P / 2 for c in cx]
    for x in mains:
        crank = crank.fuse(cq_cyl_x(rm, wm, x - wm / 2))
    for x, t in zip(cx, p["throws"]):
        py, pz = RC * np.cos(t), RC * np.sin(t)
        crank = crank.fuse(cq_cyl_x(p["pin_d"] / 2, p["pin_w"], x - p["pin_w"] / 2, py, pz))
        w = Point(0, 0).buffer(p["web_r"][0], resolution=32).union(Point(py, pz).buffer(p["web_r"][1], resolution=32)).convex_hull
        ang, sp, R = t + np.pi, p["counterweight_span"], p["counterweight_r"]
        cw = Polygon([(0, 0)] + [(R * np.cos(ang + a), R * np.sin(ang + a)) for a in np.linspace(-sp, sp, 24)]).buffer(4)
        web = w.union(cw)
        pts = [tuple(q) for q in np.array(web.exterior.coords)[:-1]]
        for dx in (-p["pin_w"] / 2 - p["web_t"] + 1, p["pin_w"] / 2 - 1):
            crank = crank.fuse(cq_yz_extrude(pts, x + dx, p["web_t"]))
    xf = cx[-1] + P / 2 + wm / 2
    crank = crank.fuse(cq_cyl_x(p["flange_d"] / 2, p["flange_w"], xf))
    ports = {
        "main": Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "shaft", "asse di banco"),
        "flange": Port((xf + p["flange_w"], 0, 0), (1, 0, 0), (0, 1, 0), "face", "faccia della flangia: volano o smorzatore"),
        "nose": Port((cx[0] - P / 2 - 45, 0, 0), (-1, 0, 0), (0, 1, 0), "shaft", "lato distribuzione"),
    }
    for i, (x, t) in enumerate(zip(cx, p["throws"])):
        ports[f"crankpin_{i + 1}"] = Port((x, RC * np.cos(t), RC * np.sin(t)), (1, 0, 0), (0, 1, 0), "pin",
                                          f"perno del cilindro {i + 1}, fase {np.degrees(t):.0f}°")
        ports[f"cylinder_{i + 1}"] = Port((x, 0, 0), (0, 1, 0), (0, 0, 1), "axis", f"asse del cilindro {i + 1}")
    info = dict(band=dict(stroke="A", rest="D"), sources=["toyota-2zr-fxe"], groups=dict(crank="steelD"),
                note="Corsa reale del 2ZR-FXE; perni e contrappesi plausibili.")
    p_out = {**p, "cylinder_x": cx}
    return Component("crankshaft", {"crank": cq_to_mesh(crank, 0.3)}, ports, p_out, info)
