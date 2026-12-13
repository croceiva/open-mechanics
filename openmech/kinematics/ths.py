"""Velocità di tutti gli alberi di una trasmissione ibrida a ripartizione (Toyota THS).

    from openmech.kinematics.ths import speeds
    speeds(90, 1600)   # km/h, giri motore -> dict(wheel, ring, ne, mg1, mg2) in giri/min

Schema P410: sole = MG1, portatreno = motore, corona = uscita; MG2 sulla corona tramite il
riduttore a portatreno fisso; corona -> ruote con rinvio e riduzione finale. Denti da
data/transmissions/<transmission>.json, raggio ruota da data/vehicles/<vehicle>.json.
"""
import math

from ..core import data
from .planetary import willis


def speeds(v_kmh, engine_rpm, transmission="toyota-p410", vehicle="prius-gen3", wheel_radius_m=None):
    """wheel_radius_m sostituisce il raggio del veicolo (es. per i casi verificati a mano)."""
    t = data.values("transmissions", transmission)
    rw = wheel_radius_m or data.values("vehicles", vehicle)["wheel_radius_m"]
    ps, rd, cg, fd = t["psd_teeth"], t["mg2_reducer_teeth"], t["counter_gear_teeth"], t["final_drive_teeth"]
    wheel = v_kmh / 3.6 / rw / (2 * math.pi) * 60
    ratio = (cg["driven"] / cg["drive"]) * (fd["ring"] / fd["pinion"])   # corona -> ruote
    ring = wheel * ratio
    mg1, _, _ = willis(ps["sun"], ps["ring"], carrier=engine_rpm, ring=ring)
    return dict(mg1=mg1, ne=engine_rpm, ring=ring, mg2=ring * rd["ring"] / rd["sun"], wheel=wheel)
