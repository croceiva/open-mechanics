"""Montaggio Lego: porte che devono coincidere coincidono, in ogni posizione."""
import numpy as np
import pytest

pytest.importorskip("cadquery")
from openmech.cad.assemblies import engine_i4  # noqa: E402


@pytest.mark.parametrize("theta", [0.0, 0.7, 2.0, 4.5])
def test_engine_ports(theta):
    a = engine_i4.build(theta=theta, with_block=False)
    for i in range(1, 5):
        assert np.allclose(a.port(f"rod_{i}", "small_end").origin, a.port(f"piston_{i}", "pin").origin, atol=1e-6)
        assert np.allclose(a.port(f"rod_{i}", "big_end").origin, a.port("crank", f"crankpin_{i}").origin, atol=1e-6)
