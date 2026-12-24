from __future__ import annotations

import math
import operator
import re
from decimal import Decimal
from functools import cached_property
from numbers import Real

from z_units import unit_registry as reg
from z_units.unit import Unit
from z_units.unit_registry import UnitRegistry
from z_units.util import camel_to_snake


class QuantityMeta(type):
    """Metaclass for Quantity that enables class-level access to unit info."""

    @property
    def unit_registry(cls) -> UnitRegistry:
        return cls.get_unit_registry()

    @property
    def base_unit(cls) -> Unit:
        return cls.unit_registry.base_unit

    @property
    def units(cls) -> list[Unit]:
        return cls.unit_registry.units

    @property
    def symbols(cls) -> list[str]:
        return cls.unit_registry.symbols


class Quantity(metaclass=QuantityMeta):
    """
    Class used to represent a Quantity

    A quantity has a value and a unit
    """

    def __init__(self, value, unit: str | Unit = None, **kwargs):
        self._kwargs = kwargs

        if value is None:
            self.value = None
            self.unit = unit
        elif isinstance(value, bool):
            # bool is a subclass of int and Real in Python; reject explicitly
            raise TypeError("Quantity value cannot be a bool")
        elif isinstance(value, str):
            match = re.match(
                r"^(?P<v>[+-]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?)(?P<u>.*)$",
                value.strip(),
            )
            if not match:
                raise ValueError(f"Cannot parse quantity string: {value!r}")
            res = match.groupdict()
            num = float(res["v"])
            if math.isnan(num) or math.isinf(num):
                raise ValueError(f"Quantity value must be finite, got {value!r}")
            self.value = num
            self.unit = unit if unit else res["u"].strip()
        elif isinstance(value, (Real, Decimal)):
            # Preserve native int/float; coerce Decimal, Fraction, and NumPy scalars to float
            num = value if isinstance(value, (int, float)) else float(value)
            if math.isnan(num) or math.isinf(num):
                raise ValueError(f"Quantity value must be finite, got {value!r}")
            self.value = num
            self.unit = unit
        else:
            raise TypeError(
                f"Unsupported value type {type(value).__name__!r}; "
                "expected a real number, string, or None"
            )

    def to(self, unit: str | Unit, **kwargs):
        unit = self.unit_registry.get_unit(str(unit))
        if unit == self.unit and not kwargs:
            return self
        merged_kwargs = {**self._kwargs, **kwargs}
        if self.value is None:
            return self.__class__(None, unit, **merged_kwargs)

        ref_value = self._unit.to_base_unit(self.value, **self._kwargs)
        value = unit.from_base_unit(ref_value, **merged_kwargs)
        return self.__class__(value, unit, **merged_kwargs)

    @classmethod
    def get_unit_registry(cls) -> UnitRegistry:
        return getattr(reg, camel_to_snake(cls.__name__))

    @cached_property
    def unit_registry(self):
        return self.get_unit_registry()

    @property
    def base_unit(self) -> Unit:
        return self.unit_registry.base_unit

    @property
    def units(self) -> list[Unit]:
        return self.unit_registry.units

    @property
    def symbols(self) -> list[str]:
        return self.unit_registry.symbols

    def to_base(self):
        return self.to(self.base_unit)

    def __repr__(self):
        if isinstance(self.value, float):
            return f"<{self.__class__.__name__}({self.value:.9}, '{self.unit.symbol}')>"
        return f"<{self.__class__.__name__}({self.value}, '{self.unit.symbol}')>"

    def __str__(self):
        return f"{self.value}"

    def __format__(self, format_spec=""):
        pos = format_spec.find("u")
        if pos > -1:
            unit = format(self.unit, format_spec[pos + 1 :])
            format_spec = format_spec[0:pos]
            if unit:
                if self.value is None:
                    return f"None {unit}"
                return " ".join([format(self.value, format_spec), unit])

        if self.value is None:
            return "None"
        return format(self.value, format_spec)

    def __mul__(self, other):
        if isinstance(other, bool):
            return NotImplemented
        if isinstance(other, (Real, Decimal)):
            scalar = other if isinstance(other, (int, float)) else float(other)
            if math.isnan(scalar) or math.isinf(scalar):
                raise ValueError(f"Multiplier must be finite, got {other!r}")
            new_value = None if self.value is None else self.value * scalar

            return self.__class__(new_value, self.unit, **self._kwargs)

        return NotImplemented

    def __rmul__(self, other):
        return self * other

    def __eq__(self, other):
        if isinstance(other, self.__class__):
            return self.to_base().value == other.to_base().value

        return NotImplemented

    def _compare(self, other, op):
        if isinstance(other, self.__class__):
            left_value, right_value = self.to_base().value, other.to_base().value
            if left_value is None or right_value is None:
                return False
            return op(left_value, right_value)

        return NotImplemented

    def __lt__(self, other):
        return self._compare(other, operator.lt)

    def __le__(self, other):
        return self._compare(other, operator.le)

    def __gt__(self, other):
        return self._compare(other, operator.gt)

    def __ge__(self, other):
        return self._compare(other, operator.ge)

    @property
    def unit(self) -> Unit:
        return self._unit

    @unit.setter
    def unit(self, value):
        if not value:
            self._unit = self.unit_registry.base_unit
        else:
            self._unit = self.unit_registry.get_unit(str(value))


class Length(Quantity):
    pass


class Area(Quantity):
    pass


class Volume(Quantity):
    pass


class Time(Quantity):
    pass


class Mass(Quantity):
    pass


class Force(Quantity):
    pass


class Substance(Quantity):
    pass


class Energy(Quantity):
    pass


class Velocity(Quantity):
    pass


class Temperature(Quantity):
    pass


class DeltaTemperature(Quantity):
    pass


class Pressure(Quantity):
    pass


class VolumeFlow(Quantity):
    pass


class MassDensity(Quantity):
    pass


class HeatFlow(Quantity):
    pass


class MolarFlow(Quantity):
    pass


class MassFlow(Quantity):
    pass


class MolarDensity(Quantity):
    pass


class MolarHeatCapacity(Quantity):
    pass


class MolarEntropy(Quantity):
    pass


class MolarHeat(Quantity):
    pass


class ThermalConductivity(Quantity):
    pass


class Viscosity(Quantity):
    pass


class SurfaceTension(Quantity):
    pass


class MassHeatCapacity(Quantity):
    pass


class MassEntropy(Quantity):
    pass


class MassHeat(Quantity):
    pass


class StandardGasFlow(Quantity):
    pass


class KinematicViscosity(Quantity):
    pass


class MolarVolume(Quantity):
    pass


class Fraction(Quantity):
    pass


class Dimensionless(Quantity):
    pass
