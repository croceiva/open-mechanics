"""Albero cilindrico (o tubo) lungo X, centrato in x=0."""
from ...core.component import Component, Port
from ...core.mesh import cyl_x


def build(name="shaft", r=10.0, length=100.0, r_in=0.0, sections=32):
    m = cyl_x(r, length, r_in=r_in, sections=sections)
    ports = {"axis": Port((0, 0, 0), (1, 0, 0), (0, 1, 0), "shaft"),
             "end_a": Port((-length / 2, 0, 0), (1, 0, 0), (0, 1, 0), "face"),
             "end_b": Port((length / 2, 0, 0), (1, 0, 0), (0, 1, 0), "face")}
    return Component(name, {name: m}, ports, dict(r=r, length=length, r_in=r_in), dict(groups={name: "shaft"}))
