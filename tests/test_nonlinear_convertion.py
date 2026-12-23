from math import isclose

from z_units import quantity as q
from z_units.environment import get_env


def test_convert():
    env = get_env()
    env.reset()
    f = q.MolarFlow(1, "Nm3/h")
    env.standard_temperature = 273.15
    assert isclose(f.value, f.to("Sm3/h").value)
    env.standard_temperature = 293.15
    assert isclose(f.to("Sm3/h").value, f.to("Sm3_20C/h").value)
    env.standard_pressure = 1e5
    assert not isclose(f.to("Sm3/h").value, f.to("Sm3_20C/h").value)

    env.reset()
