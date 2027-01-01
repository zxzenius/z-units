from z_units import quantity, unit
from z_units.environment import atm, stp
from z_units.quantity import (
    Area,
    DeltaTemperature,
    Dimensionless,
    Energy,
    Force,
    Fraction,
    HeatFlow,
    KinematicViscosity,
    Length,
    Mass,
    MassDensity,
    MassEntropy,
    MassFlow,
    MassHeat,
    MassHeatCapacity,
    MolarDensity,
    MolarEntropy,
    MolarFlow,
    MolarHeat,
    MolarHeatCapacity,
    MolarVolume,
    Pressure,
    Quantity,
    StandardGasFlow,
    Substance,
    SurfaceTension,
    Temperature,
    ThermalConductivity,
    Time,
    Velocity,
    Viscosity,
    Volume,
    VolumeFlow,
)

__all__ = [
    "atm",
    "Area",
    "DeltaTemperature",
    "Dimensionless",
    "Energy",
    "Force",
    "Fraction",
    "HeatFlow",
    "KinematicViscosity",
    "Length",
    "Mass",
    "MassDensity",
    "MassEntropy",
    "MassFlow",
    "MassHeat",
    "MassHeatCapacity",
    "MolarDensity",
    "MolarEntropy",
    "MolarFlow",
    "MolarHeat",
    "MolarHeatCapacity",
    "MolarVolume",
    "Pressure",
    "Quantity",
    "StandardGasFlow",
    "Substance",
    "SurfaceTension",
    "Temperature",
    "ThermalConductivity",
    "Time",
    "Velocity",
    "Viscosity",
    "Volume",
    "VolumeFlow",
    "convert",
    "quantity",
    "stp",
    "unit",
]

quantity_registry = {
    cls: cls.get_unit_registry().symbols for cls in quantity.Quantity.__subclasses__()
}


def convert(value, from_unit: str, to_unit: str) -> Quantity:
    """
    Convert value with unit to target unit
    :param value:
    :param from_unit:
    :param to_unit:
    :return: Quantity instance if units match, otherwise return None.

    >>> convert(1, 'm', 'ft')
    <Length(3.2808399, 'ft')>
    """
    for Q, symbols in quantity_registry.items():
        if {from_unit, to_unit}.issubset(symbols):
            return Q(value, from_unit).to(to_unit)

    raise ValueError(f"Cannot convert from '{from_unit}' to '{to_unit}'")
