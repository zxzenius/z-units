## Release v0.5.0 (2027.0101)

### Features & Improvements

- Added `stp()` context manager for temporary, exception-safe STP overrides (temperature and/or pressure).
- Added `atm()` context manager for temporary, exception-safe atmospheric pressure overrides.
- Both context managers are thread-safe and async-safe via `contextvars.ContextVar` — concurrent threads and coroutines get isolated environments.

## Release v0.4.2 (2026.1224)

### Bug Fixes

- Removed erroneous `mm` (`millimeter`) registration from the `volume` unit registry.
- Included `Environment.standard_pressure` in `Sm3` (and derived `Sm3/h`, `Sm3/d`) conversion factor calculations.
- Strict input validation in `Quantity.__init__`: raise `ValueError` for unparseable strings or non-finite values (`NaN`, `inf`), and `TypeError` for `bool` or unsupported types while supporting `Real` and `Decimal`.
- Fixed `Quantity` comparison operators (`__eq__`, `__lt__`, `__le__`, `__gt__`, `__ge__`) to implement full ordering and return `NotImplemented` for incompatible types.
- Preserved instance `_kwargs` (e.g., local `atm_pressure`) in `Quantity.__mul__`, rejected `bool` and non-finite multipliers, and aligned scalar support with `Real` and `Decimal`.
- Added numeric type guard in `Unit.__rmul__` to return `NotImplemented` for non-numeric operands.
- Lazy factor propagation: `Unit` arithmetic (`*`, `/`, `**`) and `defined_by` now produce lazily-evaluated factors, so dynamic units (e.g., Sm³) correctly propagate through derived units without manual lambda repetition.

## Release v0.4.1 (2026.0622)

### Features & Improvements

- `Quantity` with `None` value now propagates through unit conversions, arithmetic, formatting and comparisons instead of returning bare `None`.

## Release v0.4.0 (2026.0616)

### Features & Improvements

- Support class-level access for `units`, `symbols`, and `base_unit` on `Quantity` subclasses.

## Release v0.3.1 (2026.0312)

### Features & Improvements

- Export all `Quantity` subclasses (e.g., `Pressure`, `Length`) to the top-level `z_units` module namespace for direct import (e.g., `from z_units import Pressure`).

## Release v0.3.0 (2026.0311)

### Features & Improvements

- `atm_pressure` parameter in `Quantity` initialization (source environment) and `.to()` method (target environment).

### Breaking Changes

- **Drop support for Python 3.7 and 3.8.**

## Release v0.2.1 (2026.0310)

- update CI workflow

## Release v0.2.0 (2026.0309)

### Features & Improvements

- Support `atm_pressure` parameter in `Quantity` initialization and `.to()` method for flexible gauge pressure calculation without changing global configuration.

## Release v0.1.9 (2025.0320)

- Fix package name bug (z_unit -> z_units)

## Release v0.1.8 (2025.0312)

### Features & Improvements

- `environment` module for global configuration management

### Breaking Changes

- Removed `config` module in favor of new `environment` module
- Changed configuration interface: use `get_env()` instead of direct config functions

### Migration Guide

Old configuration:

```python
from z_units import config

config.set_local_atmospheric_pressure(100e3)
config.set_standard_temperature(15)
```

New configuration:

```python
from z_units.environment import get_env

env = get_env()
env.atmospheric_pressure = 100e3  # in Pa
env.standard_temperature = 273.15 + 15  # in K
```

## Release v0.1.7 (2024.0616)

### Features & Improvements

- `convert()` method for shortcut.
- `Quantity` can parse str value with unit, ie: `Length("1m")`.
