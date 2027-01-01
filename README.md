# z-units

A simple unit-converter for chemical engineers

## Features

* Gauge pressure units (MPag, kPag, psig, ...) with configurable atmospheric pressure
* Standard volume units (Sm³) with configurable STP conditions
* Thread-safe and async-safe environment via `stp()` / `atm()` context managers
* Friendly to HYSYS users
* Rich formatting options

## Installation

```shell
pip install z-units
```

## Quickstart

```python
>>> from z_units import MolarFlow, Length, Temperature, Pressure
>>> f = MolarFlow(3)
>>> f
<MolarFlow(3, 'kmol/s')>
>>> f.value, f.unit
(3, <Unit('kmol/s')>)
>>> f.to('kmol/h')
<MolarFlow(10800.0, 'kmol/h')>
>>> Length(100, 'cm') == Length(1000, 'mm')
True
>>> Temperature('100C')
<Temperature(100.0, 'C')>
>>> Pressure(15, 'psi').to('MPag')
<Pressure(0.0020963594, 'MPag')>
>>> from z_units import convert
>>> convert(1, 'm', 'ft')
<Length(3.2808399, 'ft')>
```

## Advanced Features

### Gauge Pressure Handling

The atmospheric pressure reference (default: 101325 Pa) can be configured via
the `atm()` context manager or passed as an argument locally.

**Using argument locally:**
```python
>>> from z_units import Pressure
>>> # Define source environment
>>> Pressure(100, 'kPag', atm_pressure=50e3).to('kPa')
<Pressure(150.0, 'kPa')>
>>> # Define target environment
>>> Pressure(150, 'kPa').to('kPag', atm_pressure=50e3)
<Pressure(100.0, 'kPag')>
>>> # Convert between different local environments
>>> Pressure(1, 'MPag', atm_pressure=1e5).to('MPag', atm_pressure=2e5)
<Pressure(0.9, 'MPag')>
```

**Using `atm()` context manager:**
```python
>>> from z_units import Pressure, atm
>>> Pressure(100, 'kPa').to('kPag')
<Pressure(-1.325, 'kPag')>
>>> with atm(100e3):
...     Pressure(100, 'kPa').to('kPag')
<Pressure(0.0, 'kPag')>
>>> # Automatically restored outside the block
>>> Pressure(100, 'kPa').to('kPag')
<Pressure(-1.325, 'kPag')>
```

### Standard Volume Units

Standard temperature and pressure (STP) conditions can be configured for
standard volume conversions. Default STP: 20 °C (293.15 K), 1 atm (101325 Pa).

```python
>>> from z_units import Substance, stp
>>> Substance(100, 'Nm3').to('Sm3')
<Substance(107.321984, 'Sm3')>
>>> # Temporarily change to 15°C
>>> with stp(temperature=273.15 + 15):
...     Substance(100, 'Nm3').to('Sm3')
<Substance(105.491488, 'Sm3')>
>>> # Change both temperature and pressure
>>> with stp(temperature=273.15, pressure=1e5):
...     Substance(100, 'Nm3').to('Sm3')
<Substance(101.325, 'Sm3')>
```

### Unit Formatting

Multiple formatting styles are supported:

```python
>>> from z_units import MolarEntropy
>>> x = MolarEntropy(100)
# Only value
>>> f"{x}"
'100'
# Quick style (simplified)
>>> f"{x:uq}"
'100 kJ/kmol-C'
# Python style (full)
>>> f"{x:up}"
'100 kJ/(kmol*C)'
```

## Predefined Quantities

* Length (m, km, cm, mm, ft, in, ...)
* Area (m2, km2, ...)
* Volume (m3, L, mL, ...)
* Time (s, min, h, ...)
* Mass (kg, g, lb, ...)
* Force (N, kN, ...)
* Substance (mol, kmol, ...)
* Energy (J, kJ, kWh, ...)
* Velocity (m/s, km/h, ...)
* Temperature (K, C, F)
* DeltaTemperature (K, C, F)
* Pressure (Pa, kPa, kPag, MPa, MPag, bar, barg, psi, psig, ...)
* VolumeFlow (m3/s, L/min, ...)
* StandardGasFlow (Sm3/s, Sm3/h, ...)
* MolarFlow (mol/s, kmol/h, Nm3/h, Sm3/h, ...)
* MassFlow (kg/s, t/h, ...)
* MassDensity (kg/m3, g/cm3, ...)
* MolarDensity (mol/m3, kmol/m3)
* MassHeatCapacity (J/kg-K, kJ/kg-K, ...)
* MolarHeatCapacity (J/mol-K, kJ/kmol-K, ...)
* MassEntropy (kJ/kg-C)
* MolarEntropy (kJ/kmol-C)
* MassHeat (kJ/kg, Btu/lb, ...)
* MolarHeat (kJ/kmol, kcal/mol, ...)
* HeatFlow (kJ/s, kW, MW, Btu/h, ...)
* ThermalConductivity (W/m-K)
* Viscosity (Pa-s, cP)
* KinematicViscosity (cSt)
* SurfaceTension (dyne/cm, dyn/cm)
* Fraction (%, ppm)
* Dimensionless

## Environment Configuration

Use `stp()` and `atm()` context managers for safe, temporary overrides. They are
exception-safe (auto-restore on error) and thread/async-safe (each context gets
an isolated copy).

```python
>>> from z_units import stp, atm

# Override STP temperature
>>> with stp(temperature=288.15):
...     ...  # Sm³ conversions use 15°C here

# Override atmospheric pressure
>>> with atm(95000):
...     ...  # gauge conversions use 95 kPa here

# Combine both
>>> with stp(temperature=273.15), atm(95000):
...     ...

# Nest freely — inner values inherit from outer
>>> with stp(temperature=273.15):
...     with stp(pressure=1e5):  # temperature stays 273.15 K
...         ...
```

## About

As a chemical engineer, the Gauge-Pressure units are very useful to me. Unfortunately
those units are not supported in some popular modules, so I reinvent the wheel.

## License

MIT License
