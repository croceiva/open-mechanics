"""Trasmissione ibrida Toyota THS-II (Prius terza generazione, P410) con il suo motore,
montata dai mattoncini della libreria.

Catena: motore 2ZR-FXE -> smorzatore -> albero d'ingresso -> portatreno del ripartitore;
MG1 sul sole; corona nell'ingranaggio composto (corona ripartitore + dentatura di rinvio 54 +
corona del riduttore MG2); MG2 sul sole del riduttore a portatreno fisso; rinvio 55, pignone
24 e corona 77 verso il differenziale.

Da data/transmissions/toyota-p410.json: denti, satelliti, ordine dei pezzi, lunghezza totale e
misure di MG1 e MG2 sono di fascia A (ORNL/TM-2010/253, Toyota EVS24); moduli, elica,
larghezze dei denti e posizioni assiali esatte vengono dal blocco "model" (fascia D).

    from openmech.cad.powertrain import ths2_p410
    asm = ths2_p410.build(theta_engine=0.3, phi_mg1=0.0)
    asm.export("build/cad/powertrain/ths2_p410")
"""
import math

import numpy as np
import trimesh
from shapely.geometry import Point

from ...core import data
from ...core.component import Assembly, Component, Port
from ...core.mesh import extrude_x, concat
from ...kinematics.phases import ring_phase, fixed_carrier_sun_phase, external_pair_phase
from ..elements import gear, shaft
from ..engine import inline4
from ..electric import motor_generator
from ..transmission import planetary, torsional_damper

TF = trimesh.transformations
G_COUNTER = -2.0     # direzione dell'asse del rinvio attorno all'asse principale (rad)
G_FINAL = -2.2       # direzione dell'asse del differenziale attorno al rinvio (rad)


def parts():
    """Tutti i componenti della trasmissione, costruiti una volta (servono anche al video)."""
    d = data.load("transmissions", "toyota-p410")
    v, mdl = {k: x["v"] for k, x in d["values"].items()}, d["model"]
    ps, rd = v["psd_teeth"], v["mg2_reducer_teeth"]
    m1, m2, mc, mf = mdl["module_psd"], mdl["module_mg2_reducer"], mdl["module_counter"], mdl["module_final"]
    b = mdl["helix_deg"]
    C = {}
    C["psd"] = planetary.build(zs=ps["sun"], zp=ps["planet"], zr=ps["ring"], planets=ps["planets"], module=m1,
                                       center_distance=27 * m1, beta_deg=b)
    C["msr"] = planetary.build(zs=rd["sun"], zp=rd["planet"], zr=rd["ring"], planets=rd["planets"], module=m2, beta_deg=b,
                                       width_sun=28, width_planet=27, width_ring=28, sun_bore_r=10, planet_bore_r=6,
                                       carrier=dict(plates=(17.0,), plate_t=6, pin_r=5.8, pin_len=40, hole_r=6, inner_r=12, lobe_r=11))
    cg = v["counter_gear_teeth"]
    fd = v["final_drive_teeth"]
    cd = gear.build("counter_drive", z=cg["drive"], module=mc, width=26, beta_deg=b, hand=+1, bore_r=88)
    C["cv"] = gear.build("counter_driven", z=cg["driven"], module=mc, width=26, beta_deg=b, hand=-1, bore_r=16)
    C["fp"] = gear.build("final_pinion", z=fd["pinion"], module=mf, width=34, beta_deg=b, hand=+1, bore_r=14)
    C["fr"] = gear.build("final_ring", z=fd["ring"], module=mf, width=34, beta_deg=b, hand=-1, bore_r=40)
    # ingranaggio composto: corona del ripartitore + rinvio 54 + corona del riduttore + tamburo
    ringP = C["psd"].parts["ring"].copy(); ringP.apply_translation((-60, 0, 0))
    ringM = C["msr"].parts["ring"].copy(); ringM.apply_translation((65, 0, 0))
    drum = extrude_x(Point(0, 0).buffer(96, quad_segs=64).difference(Point(0, 0).buffer(89, quad_segs=64)), 100, x=2)
    C["compound"] = Component("ths_compound", {"compound": concat([ringP, cd.parts["counter_drive"], ringM, drum])},
                              {"axis": Port((0, 0, 0)), "psd_ring": Port((-60, 0, 0)), "msr_ring": Port((65, 0, 0)),
                               "counter_drive": Port((0, 0, 0))},
                              dict(), dict(band="D", groups=dict(compound="ghost"),
                                           note="corona ripartitore a x=-60, rinvio 54 a x=0, corona riduttore a x=+65"))
    g1, g2 = v["mg1"], v["mg2"]        # misure ORNL (fascia A); testate, cave e magneti di MG1 fascia D
    C["mg1"] = motor_generator.build("mg1", stator_od=g1["stator_od"], stator_id=g1["stator_id"], length=g1["stack"],
                                     rotor_od=g1["rotor_od"], rotor_id=g1["rotor_id"], rotor_stack=None, slots=g1["slots"],
                                     poles=v["mg1_poles"], slot_depth=mdl["mg1_slot_depth"], slot_opening=mdl["mg1_slot_opening"],
                                     slot_frac=0.75, endturn_len=mdl["mg1_endturn_mm"], magnet=tuple(mdl["mg1_magnet_mm"]),
                                     magnet_depth=13.0, magnet_spread=12.5)
    C["mg2"] = motor_generator.build("mg2", stator_od=g2["stator_od"], stator_id=g2["stator_id"], length=g2["stack"],
                                     rotor_od=g2["rotor_od"], rotor_id=g2["rotor_id"], rotor_stack=g2["rotor_stack"],
                                     slots=g2["slots"], poles=v["mg2_poles"], slot_depth=g2["slot_depth"],
                                     slot_opening=g2["slot_opening"], endturn_len=mdl["mg2_endturn_mm"],
                                     magnet=tuple(v["mg2_magnet_mm"][1:]), magnet_depth=14.0, magnet_spread=13.0)
    C["damper"] = torsional_damper.build()
    C["meta"] = dict(v=v, mdl=mdl, a_counter=(cg["drive"] + cg["driven"]) / 2 * mc, a_final=(fd["pinion"] + fd["ring"]) / 2 * mf)
    return C


def build(theta_engine=0.0, phi_mg1=0.0, with_engine=True, C=None):
    """Posa statica: theta_engine = angolo del motore/portatreno, phi_mg1 = angolo del sole.
    La corona, MG2, il rinvio e il differenziale seguono il vincolo degli ingranaggi."""
    C = C or parts()
    X = C["meta"]["mdl"]["layout_x_mm"]
    v = C["meta"]["v"]
    ps, rd = v["psd_teeth"], v["mg2_reducer_teeth"]
    asm = Assembly("ths2_p410", info=dict(vehicle="prius-gen3", transmission="toyota-p410"),
                   params=dict(theta_engine=theta_engine, phi_mg1=phi_mg1, layout_x_mm=X))
    tx = lambda x, y=0, z=0: TF.translation_matrix((x, y, z))
    rx = lambda a: TF.rotation_matrix(a, (1, 0, 0))
    if with_engine:
        asm.add_assembly("engine", inline4.build("2zr-fxe", theta=theta_engine), tx(X["engine"]))
    asm.add("damper", C["damper"], tx(X["damper"]) @ rx(theta_engine))
    asm.add("input_shaft", shaft.build("input_shaft", 13, X["psd"] - X["damper"]), tx((X["psd"] + X["damper"]) / 2) @ rx(theta_engine))
    # MG1: statore fisso, rotore sul sole
    asm.add("mg1_stator", C["mg1"].subset(["stator", "windings"], "mg1.stator"), tx(X["mg1"]))
    asm.add("mg1_rotor", C["mg1"].subset(["rotor", "magnets"], "mg1.rotor"), tx(X["mg1"]) @ rx(phi_mg1))
    # ripartitore (la corona è nel composto)
    planetary.mount(asm, "psd", C["psd"], tx(X["psd"]), theta_engine, phi_mg1, with_ring=False)
    phi_ring = ring_phase(theta_engine, phi_mg1, ps["sun"], ps["planet"], ps["ring"])
    asm.add("compound", C["compound"], tx(X["compound"]) @ rx(phi_ring))
    # riduttore di MG2 a portatreno fisso
    phi_sun2 = fixed_carrier_sun_phase(phi_ring, rd["planet"], rd["ring"], rd["sun"])
    planetary.mount(asm, "msr", C["msr"], tx(X["mg2_reducer"]), 0.0, phi_sun2, with_ring=False)
    asm.add("mg2_stator", C["mg2"].subset(["stator", "windings"], "mg2.stator"), tx(X["mg2"]))
    asm.add("mg2_rotor", C["mg2"].subset(["rotor", "magnets"], "mg2.rotor"), tx(X["mg2"]) @ rx(phi_sun2))
    # rinvio e riduzione finale
    a1, a2 = C["meta"]["a_counter"], C["meta"]["a_final"]
    cy, cz = a1 * math.cos(G_COUNTER), a1 * math.sin(G_COUNTER)
    cg, fd = v["counter_gear_teeth"], v["final_drive_teeth"]
    phi_cv = external_pair_phase(G_COUNTER, phi_ring, cg["drive"], cg["driven"])
    FX = X["compound"] + 150
    asm.add("counter_driven", C["cv"], tx(X["compound"], cy, cz) @ rx(phi_cv))
    asm.add("final_pinion", C["fp"], tx(FX, cy, cz) @ rx(phi_cv))
    asm.add("counter_shaft", shaft.build("counter_shaft", 15, FX - X["compound"] + 40), tx((FX + X["compound"]) / 2, cy, cz) @ rx(phi_cv))
    dy, dz = cy + a2 * math.cos(G_FINAL), cz + a2 * math.sin(G_FINAL)
    asm.add("final_ring", C["fr"], tx(FX, dy, dz) @ rx(external_pair_phase(G_FINAL, phi_cv, fd["pinion"], fd["ring"])))
    asm.expose("wheels", "final_ring", "axis")
    return asm
