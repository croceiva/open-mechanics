"""Ruota dentata esterna a evolvente, dritta o elicoidale.

Asse X, centrata in x=0, dente 0 ad angolo 0. Porta 'axis'.
bore_r è il RAGGIO del foro (0 = piena).
"""
from ...core.component import Component, Port
from .involute import ext_gear
from .helical import gear_mesh, transverse_module

DEFAULTS = dict(z=30, module=2.0, module_type="transverse", width=20.0, beta_deg=0.0, hand=+1,
                bore_r=0.0, simplify=0.02, shrink=0.06, layers=6)


def build(name="gear", **kw):
    p = {**DEFAULTS, **kw}
    mt = transverse_module(p["module"], p["beta_deg"], p["module_type"])
    prof = ext_gear(p["z"], mt, bore=p["bore_r"])
    m = gear_mesh(prof, p["z"], mt, p["width"], p["beta_deg"], p["hand"], layers=p["layers"],
                  simplify=p["simplify"], shrink=p["shrink"])
    ports = {"axis": Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "shaft")}
    info = dict(band="D", groups={name: "steel"}, pitch_radius=p["z"] * mt / 2)
    return Component(name, {name: m}, ports, {**p, "mt": mt}, info)
