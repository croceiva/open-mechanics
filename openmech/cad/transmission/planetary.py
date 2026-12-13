"""Rotismo epicicloidale semplice: sole, n satelliti, corona, portatreno.

Asse X. Sole e corona generati per inviluppo con un utensile a forma di satellite
all'interasse di lavoro (profili veri, niente compenetrazione). Le parti stanno tutte con
centro in x=0 e il satellite è al centro: i satelliti si piazzano con le porte 'planet_<k>'
oppure, già in fase, con mount().

Porte: 'sun', 'carrier', 'ring' (assi), 'planet_<k>' (assi dei satelliti, angolo 0 = +Y).
Valori predefiniti: ripartitore della Prius P410 (30/23/78, 4 satelliti, fascia A),
modulo 2,2 e interasse 27·m (fascia D).
"""
import numpy as np
import trimesh
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

from ...core.component import Component, Port
from ...core.export import cached
from ...core.mesh import extrude_x, cyl_x
from ..elements.involute import sun_gear, ext_gear, ring_gear
from ..elements.helical import gear_mesh
from ...kinematics.phases import planet_phase, ring_phase

TF = trimesh.transformations

DEFAULTS = dict(
    zs=30, zp=23, zr=78, planets=4, module=2.2, center_distance=None,
    beta_deg=18.0, hand=+1,                  # verso dell'elica del sole; satelliti e corona opposti
    width_sun=30.0, width_planet=29.0, width_ring=30.0,
    sun_bore_r=14.0, planet_bore_r=7.0, ring_outer_r=95.0,
    carrier=dict(plates=(-19.0, 19.0), plate_t=6.0, pin_r=6.8, pin_len=44.0, hole_r=7.0, inner_r=16.0, lobe_r=13.0),
)


def profiles(p):
    a = p["center_distance"] or (p["zs"] + p["zp"]) / 2 * p["module"]
    key = dict(zs=p["zs"], zp=p["zp"], zr=p["zr"], m=p["module"], a=a, sb=p["sun_bore_r"], pb=p["planet_bore_r"], ro=p["ring_outer_r"])
    return a, cached("planetary-profiles", key, lambda: dict(
        sun=sun_gear(p["zs"], p["zp"], p["module"], a, bore=p["sun_bore_r"]),
        planet=ext_gear(p["zp"], p["module"], bore=p["planet_bore_r"]),
        ring=ring_gear(p["zr"], p["zp"], p["module"], a, outer=p["ring_outer_r"])))


def carrier_plate(a, n, hole_r, inner_r, lobe_r):
    ts = np.arange(n) * 2 * np.pi / n
    g = unary_union([Point(0, 0).buffer(a * 0.55, resolution=48)] + [Point(a * np.cos(t), a * np.sin(t)).buffer(lobe_r, resolution=32) for t in ts])
    g = unary_union([g] + [Polygon([(0, 0), (a * np.cos(t - 0.25), a * np.sin(t - 0.25)), (a * np.cos(t + 0.25), a * np.sin(t + 0.25))]).buffer(6) for t in ts])
    g = g.difference(Point(0, 0).buffer(inner_r, resolution=48))
    for t in ts:
        g = g.difference(Point(a * np.cos(t), a * np.sin(t)).buffer(hole_r, resolution=24))
    return g


def build(**kw):
    p = {**DEFAULTS, **kw}
    p["carrier"] = {**DEFAULTS["carrier"], **kw.get("carrier", {})}
    a, G = profiles(p)
    m, b, h = p["module"], p["beta_deg"], p["hand"]
    parts = {
        "sun": gear_mesh(G["sun"], p["zs"], m, p["width_sun"], b, +h),
        "planet": gear_mesh(G["planet"], p["zp"], m, p["width_planet"], b, -h),
        "ring": gear_mesh(G["ring"], p["zr"], m, p["width_ring"], b, -h),
    }
    c = p["carrier"]
    pl = carrier_plate(a, p["planets"], c["hole_r"], c["inner_r"], c["lobe_r"])
    plates = [extrude_x(pl, c["plate_t"], x=x, simplify=0.05) for x in c["plates"]]
    pins = [cyl_x(c["pin_r"], c["pin_len"], y=a * np.cos(t), z=a * np.sin(t), sections=24)
            for t in np.arange(p["planets"]) * 2 * np.pi / p["planets"]]
    parts["carrier"] = trimesh.util.concatenate(plates + pins)
    ports = {k: Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "shaft") for k in ("sun", "carrier", "ring")}
    for k, t in enumerate(np.arange(p["planets"]) * 2 * np.pi / p["planets"]):
        ports[f"planet_{k + 1}"] = Port((0, a * np.cos(t), a * np.sin(t)), (1, 0, 0), (0, 1, 0), "pin")
    info = dict(band=dict(teeth="A", rest="D"), groups=dict(sun="steel", planet="steel", ring="ghost", carrier="steelD"),
                center_distance=a, _profiles=G)
    return Component("planetary_gearset", parts, ports, {**p, "center_distance": a}, info)


def mount(asm, prefix, gs, T, phi_carrier=0.0, phi_sun=0.0, with_ring=True, fixed_carrier=False):
    """Aggiunge sole, portatreno, satelliti (e corona) come istanze separate e in fase.

    T: posizione dell'asse del rotismo nell'assieme. phi_*: angoli (rad) attorno a X.
    Restituisce i nomi delle istanze. Per un riduttore a portatreno fisso usare phi_carrier=0
    e la fase del sole da openmech.kinematics.fixed_carrier_sun_phase.
    """
    p = gs.params
    zs, zp, zr, n = p["zs"], p["zp"], p["zr"], p["planets"]
    a = p["center_distance"]
    rx = lambda ang: TF.rotation_matrix(ang, (1, 0, 0))
    names = {}
    asm.add(f"{prefix}_sun", gs.subset("sun", f"{gs.name}.sun"), T @ rx(phi_sun))
    asm.add(f"{prefix}_carrier", gs.subset("carrier", f"{gs.name}.carrier"), T @ rx(phi_carrier))
    planet = gs.subset("planet", f"{gs.name}.planet")
    for k in range(n):
        th = phi_carrier + k * 2 * np.pi / n
        ph = planet_phase(th, phi_sun, zs, zp)
        Tp = T @ TF.translation_matrix((0, a * np.cos(th), a * np.sin(th))) @ rx(ph)
        asm.add(f"{prefix}_planet_{k + 1}", planet, Tp)
    if with_ring:
        asm.add(f"{prefix}_ring", gs.subset("ring", f"{gs.name}.ring"), T @ rx(ring_phase(phi_carrier, phi_sun, zs, zp, zr)))
    return names


def preview(**kw):
    """Rotismo montato (satelliti al loro posto e in fase), per vederlo o fotografarlo."""
    from ...core.component import Assembly
    gs = build(**kw)
    a = Assembly("planetary_gearset_preview")
    mount(a, "pg", gs, np.eye(4), 0.0, 0.0)
    return a
