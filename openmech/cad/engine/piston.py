"""Pistone completo: pistone, tre fasce elastiche, spinotto, due anelli d'arresto.

Sistema locale: origine al centro dello spinotto, asse del cilindro +Y (cielo verso +Y),
spinotto lungo X. Il pistone si monta sulla biella facendo coincidere la porta 'pin' con la
porta 'small_end' della biella; nel cilindro scorre lungo la porta 'bore'.

Valori predefiniti: alesaggio del Toyota 2ZR-FXE (80,5 mm, fascia A). Altezza di
compressione, pacco fasce, cave e alleggerimenti sono plausibili ma non documentati (fascia D).
"""
from __future__ import annotations

import numpy as np

from ...core.component import Component, Port
from ...core.mesh import cq_cyl_x, cq_cyl_y, cq_box, cq_to_mesh

DEFAULTS = dict(
    bore=80.5,               # mm, alesaggio
    clearance=0.15,          # mm, gioco radiale pistone-canna
    compression_height=26.5, # mm, centro spinotto -> cielo
    skirt=30.0,              # mm, centro spinotto -> fondo del mantello (lati di spinta)
    crown_thickness=7.0,
    crown_chamfer=(0.7, 1.0),
    # cave delle fasce dal basso verso l'alto: (quota inferiore dal centro spinotto, altezza)
    grooves=((8.0, 2.5), (13.5, 1.5), (18.0, 1.2)),   # raschiaolio, seconda, prima
    groove_depth=3.1,
    belt_wall=3.5,           # spessore sotto le cave delle fasce
    skirt_wall=2.8,          # spessore del mantello
    window_x=31.0,           # piano dei pannelli sui lati dello spinotto (mantello "a pattino")
    window_half_z=26.0,
    panel_thickness=3.0, panel_bottom=-16.0,
    boss_d=30.0, boss_gap=26.0,      # bossoli: luce centrale per il piede di biella (largo 22)
    pin_hole_d=21.0, pin_d=20.6, pin_bore_d=12.0, pin_len=57.6,
    valve_pockets=((15.0, 26.0, 1.4), (-15.0, 26.0, 1.4)),  # (z, diametro, profondità) sul cielo
    oil_drain_holes=8, oil_drain_d=2.5,
    ring_gap_deg=4.0,
)


def build(**kw) -> Component:
    import cadquery as cq
    p = {**DEFAULTS, **kw}
    R = p["bore"] / 2 - p["clearance"]
    CH, SK = p["compression_height"], p["skirt"]
    rg = R - p["groove_depth"]
    cx, cy = p["crown_chamfer"]

    # ---- profilo di rivoluzione (raggio, quota)
    prof = [(0, -SK), (R, -SK)]
    for y0, h in p["grooves"]:
        prof += [(R, y0), (rg, y0), (rg, y0 + h), (R, y0 + h)]
    prof += [(R, CH - cy), (R - cx, CH), (0, CH)]
    body = cq.Workplane("XY").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()

    # ---- interno: mantello sottile, cintura delle fasce più spessa, cielo pieno
    y_belt = p["grooves"][0][0] - 1.0
    y_crown = CH - p["crown_thickness"]
    body = body.cut(cq_cyl_y(R - p["skirt_wall"], y_belt + SK + 1, -SK - 1))
    body = body.cut(cq_cyl_y(rg - p["belt_wall"], y_crown - y_belt + 0.01, y_belt))

    # ---- mantello a pattino: sui lati dello spinotto resta solo un pannello incassato
    wx, hz, t = p["window_x"], p["window_half_z"], p["panel_thickness"]
    y_win = p["grooves"][0][0] - 2.5
    cyl_R = cq_cyl_y(R, CH + SK, -SK)
    for s in (1, -1):
        body = body.cut(cq_box(2 * R, y_win + SK + 1, 2 * hz, (s * (wx + R), (y_win - SK - 1) / 2, 0)))
        panel = cq_box(t, y_win - p["panel_bottom"], 2 * hz, (s * (wx - t / 2), (y_win + p["panel_bottom"]) / 2, 0))
        body = body.fuse(panel.intersect(cyl_R))
        # bossolo: dal pannello verso l'interno, con la luce per la biella
        g = p["boss_gap"] / 2
        boss = cq_cyl_x(p["boss_d"] / 2, wx - g, g if s > 0 else -wx)
        # nervatura che lega il bossolo al cielo
        rib = cq_box(wx - g, y_crown + 0.5, p["boss_d"] * 0.55, (s * (g + wx) / 2, y_crown / 2, 0))
        body = body.fuse(boss).fuse(rib)
    body = body.cut(cq_cyl_x(p["pin_hole_d"] / 2, 4 * R, -2 * R))
    # sedi degli anelli d'arresto
    for s in (1, -1):
        body = body.cut(cq_cyl_x(p["pin_hole_d"] / 2 + 0.8, 1.2, s * (p["pin_len"] / 2 + 0.3) - 0.6))

    # ---- scarichi valvole sul cielo
    for z, d, depth in p["valve_pockets"]:
        body = body.cut(cq_cyl_y(d / 2, depth, CH - depth + 0.0001, z=z))

    # ---- fori di drenaggio nella cava del raschiaolio
    y0, h = p["grooves"][0]
    for k in range(p["oil_drain_holes"]):
        a = (k + 0.5) * 2 * np.pi / p["oil_drain_holes"]
        hole = cq.Solid.makeCylinder(p["oil_drain_d"] / 2, R, cq.Vector(0, y0 + h / 2, 0),
                                     cq.Vector(np.cos(a), 0, np.sin(a)))
        body = body.cut(hole)

    parts = {"piston": cq_to_mesh(body, 0.1, 0.1)}

    # ---- fasce elastiche (con la luce, tagliata a +Z)
    gap = p["ring_gap_deg"]

    def ring(r_in, r_out, ya, yb):
        prof = [(r_in, ya), (r_out, ya), (r_out, yb), (r_in, yb)]
        return cq.Workplane("XY").polyline(prof).close().revolve(360 - gap, (0, 0, 0), (0, 1, 0)).rotate(
            (0, 0, 0), (0, 1, 0), 90 + gap / 2).val()

    ro = p["bore"] / 2 - 0.05
    (yo, ho), (y2, h2), (y1, h1) = p["grooves"]
    parts["ring_top"] = cq_to_mesh(ring(rg + 0.15, ro, y1 + 0.05, y1 + h1 - 0.05), 0.05, 0.06)
    parts["ring_second"] = cq_to_mesh(ring(rg + 0.15, ro - 0.02, y2 + 0.05, y2 + h2 - 0.05), 0.05, 0.06)
    rail = 0.45
    oil = ring(rg + 0.15, ro, yo + 0.05, yo + 0.05 + rail).fuse(
        ring(rg + 0.15, ro, yo + ho - 0.05 - rail, yo + ho - 0.05)).fuse(
        ring(rg + 0.4, ro - 1.2, yo + 0.05 + rail, yo + ho - 0.05 - rail))
    parts["ring_oil"] = cq_to_mesh(oil, 0.05, 0.06)

    # ---- spinotto e anelli d'arresto
    L = p["pin_len"]
    parts["wrist_pin"] = cq_to_mesh(cq_cyl_x(p["pin_d"] / 2, L, -L / 2).cut(cq_cyl_x(p["pin_bore_d"] / 2, L + 2, -L / 2 - 1)), 0.1, 0.1)
    import trimesh
    clips = []
    for s in (1, -1):
        t = trimesh.creation.torus(major_radius=p["pin_hole_d"] / 2 + 0.1, minor_radius=0.7, major_sections=32, minor_sections=8)
        t.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, (0, 1, 0)))
        t.apply_translation((s * (L / 2 + 0.3), 0, 0))
        clips.append(t)
    parts["circlips"] = trimesh.util.concatenate(clips)

    ports = {
        "pin": Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "bore", "asse dello spinotto: va sulla porta small_end della biella"),
        "crown": Port((0, CH, 0), (0, 1, 0), (0, 0, 1), "face", "centro del cielo, normale verso la camera di combustione"),
        "bore": Port((0, 0, 0), (0, 1, 0), (0, 0, 1), "axis", "asse del cilindro: il pistone scorre lungo questa porta"),
    }
    info = dict(
        band=dict(bore="A", rest="D"),
        sources=["toyota-2zr-fxe"],
        groups=dict(piston="piston", ring_top="steel", ring_second="steel", ring_oil="steel", wrist_pin="shaft", circlips="steel"),
        note="Alesaggio reale del 2ZR-FXE; forma del pistone, fasce e cave plausibili ma non documentate.",
    )
    return Component("piston", parts, ports, p, info)


def legacy_mesh(c: Component):
    """Pistone con le fasce in un'unica mesh: il nodo 'piston' delle pagine del progetto ibrido-toyota."""
    import trimesh
    return trimesh.util.concatenate([c.parts[k] for k in ("piston", "ring_top", "ring_second", "ring_oil")])
