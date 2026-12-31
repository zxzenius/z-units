import pytest

from z_units import unit
from z_units.unit_registry import UnitRegistry


def test_rejected_second_base_does_not_register_the_unit():
    registry = UnitRegistry("length")
    meter = unit.Unit("m")
    foot = unit.Unit("ft", factor=0.3048)
    registry.register(meter, is_base=True)

    with pytest.raises(ValueError, match="Base unit already set"):
        registry.register(foot, is_base=True)

    assert registry.symbols == ["m"]
    assert registry.base_unit is meter
    registry.register(foot)
    assert registry.get_unit("ft") is foot


def test_unit():
    print()
    print(repr(unit.kilojoule_per_kilogram_celsius))
    print("Format Test")
    print(f"Default Style: {unit.kilojoule_per_kilogram_celsius}")
    print(f"Quick Style: {unit.kilojoule_per_kilogram_celsius:q}")
    print(f"Python Style: {unit.kilojoule_per_kilogram_celsius:p}")
    print("multiply")
    print((unit.minute * unit.minute).factor)
    print((10 * unit.minute).factor)
    # assert False


def test_unit_rmul_rejects_non_numeric():
    with pytest.raises(TypeError):
        _ = "a" * unit.meter
