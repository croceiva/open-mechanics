"""Auto "normale": motore 2ZR-FXE, volano, frizione, cambio manuale a 5 marce, riduzione
finale e differenziale (stesso stile della trasmissione ibrida, per il confronto nel progetto ibrido-toyota).
Layout come nel modello del video: volano a x=-95, cambio a x=+52 (fascia D)."""
import math

import trimesh

from ...core import data
from ...core.component import Assembly
from ...core.mesh import cyl_x
from ...kinematics.phases import external_pair_phase
from ..engine import flywheel, inline4
from ..transmission import clutch, manual_gearbox, final_drive

TF = trimesh.transformations
LAYOUT = dict(engine=-180.0, flywheel=-95.0, disc=-78.0, cover=-70.0, bearing=-28.0, gearbox=52.0,
              out_dir=-2.0, final_dir=-2.2)
SLEEVE = {1: ("12", 8), 2: ("12", -8), 3: ("34", 8), 4: ("34", -8), 5: ("5", 8)}


def build(theta=0.0, gear_engaged=3, with_engine=True):
    L = LAYOUT
    gb, fd, cl = manual_gearbox.build(), final_drive.build(), clutch.build()
    asm = Assembly("manual_drivetrain_5", params=dict(theta=theta, gear=gear_engaged, layout=L))
    tx = lambda x, y=0, z=0: TF.translation_matrix((x, y, z))
    rx = lambda a: TF.rotation_matrix(a, (1, 0, 0))
    if with_engine:
        asm.add_assembly("engine", inline4.build("2zr-fxe", theta=theta), tx(L["engine"]))
    asm.add("flywheel", flywheel.build(), tx(L["flywheel"]) @ rx(theta))
    asm.add("clutch_disc", cl.subset("disc", "clutch.disc"), tx(L["disc"]) @ rx(theta))
    asm.add("clutch_cover", cl.subset("cover", "clutch.cover"), tx(L["cover"]) @ rx(theta))
    asm.add("clutch_bearing", cl.subset("bearing", "clutch.bearing"), tx(L["bearing"]) @ rx(theta))
    asm.add("input_shaft", gb.subset("input_shaft", "gearbox.input"), tx(L["gearbox"]) @ rx(theta))
    A = gb.info["center_distance"]
    oy, oz = A * math.cos(L["out_dir"]), A * math.sin(L["out_dir"])
    ratios = gb.params
    pairs = data.values("transmissions", gb.params["gearset"])["gears"]
    out_a = 0.0
    for n in "12345":
        z1, z2 = pairs[n]
        a = external_pair_phase(L["out_dir"], theta, z1, z2)
        asm.add(f"idler_{n}", gb.subset(f"idler_{n}", f"gearbox.idler_{n}"), tx(L["gearbox"], oy, oz) @ rx(a))
        if int(n) == gear_engaged:
            out_a = a
    asm.add("output_shaft", gb.subset("output_shaft", "gearbox.output"), tx(L["gearbox"], oy, oz) @ rx(out_a))
    eng = SLEEVE[gear_engaged]
    for k, x in gb.params["hubs"].items():
        asm.add(f"hub_{k}", gb.subset(f"hub_{k}", f"gearbox.hub_{k}"), tx(L["gearbox"], oy, oz) @ rx(out_a))
        dx = eng[1] if eng[0] == k else 0
        asm.add(f"sleeve_{k}", gb.subset(f"sleeve_{k}", f"gearbox.sleeve_{k}"), tx(L["gearbox"] + x + dx, oy, oz) @ rx(out_a))
    asm.add("final_pinion", fd.subset("pinion", "final.pinion"), tx(L["gearbox"], oy, oz) @ rx(out_a))
    AF = fd.info["center_distance"]
    dy, dz = oy + AF * math.cos(L["final_dir"]), oz + AF * math.sin(L["final_dir"])
    z1, z2 = data.values("transmissions", fd.params["gearset"])["final"]
    fr = external_pair_phase(L["final_dir"], out_a, z1, z2)
    asm.add("final_ring", fd.subset(["ring", "diff"], "final.ring"), tx(L["gearbox"], dy, dz) @ rx(fr))
    return asm


def case_hull(A, AF, out_dir=-2.0, final_dir=-2.2):
    """Carter convesso trasparente attorno a frizione, cambio e differenziale (nel sistema del cambio)."""
    import numpy as np
    oy, oz = A * math.cos(out_dir), A * math.sin(out_dir)
    dy, dz = oy + AF * math.cos(final_dir), oz + AF * math.sin(final_dir)
    pts = []

    def ring(x0, x1, cy, cz, r, n=40):
        for t in np.linspace(0, 2 * np.pi, n, endpoint=False):
            for x in (x0, x1):
                pts.append((x, cy + r * math.cos(t), cz + r * math.sin(t)))
    ring(-165, -40, 0, 0, 152); ring(-40, 265, 0, 0, 64); ring(-40, 265, oy, oz, 62); ring(-85, 55, dy, dz, 138)
    return trimesh.convex.convex_hull(np.array(pts))
