from __future__ import annotations

import contextvars
from collections import namedtuple
from contextlib import contextmanager
from typing import Generator

from z_units.constant import ATM

STP = namedtuple("STP", ["temperature", "pressure"])

# Default STP: 20 °C (293.15 K), 1 atm (101325 Pa)
DEFAULT_STANDARD_TEMPERATURE = 293.15
DEFAULT_STANDARD_PRESSURE = ATM


class Environment:
    """Global environment parameters for unit conversions.

    Controls standard conditions (STP) for gas volume conversions and
    atmospheric pressure for gauge/absolute pressure conversions.

    In simple scripts, use ``get_env()`` to access and modify the global
    instance directly.  In multi-threaded or async applications, use the
    ``stp()`` and ``atm()`` context managers for safe, isolated overrides.
    """

    def __init__(self):
        self.reset()

    def reset(self):
        """Reset all parameters to defaults (20 °C, 1 atm)."""
        self._atmospheric_pressure = ATM
        self._standard_temperature = DEFAULT_STANDARD_TEMPERATURE
        self._standard_pressure = DEFAULT_STANDARD_PRESSURE

    @property
    def atmospheric_pressure(self) -> float:
        """Atmospheric pressure in Pa"""
        return self._atmospheric_pressure

    @atmospheric_pressure.setter
    def atmospheric_pressure(self, value: float):
        """Atmospheric pressure in Pa"""
        if value <= 0:
            raise ValueError("Atmospheric pressure shall be positive")
        self._atmospheric_pressure = value

    @property
    def stp(self) -> STP:
        """Standard temperature in K and pressure in Pa"""
        return STP(self.standard_temperature, self.standard_pressure)

    @property
    def standard_condition(self) -> STP:
        return self.stp

    @property
    def standard_temperature(self) -> float:
        """Standard temperature in K"""
        return self._standard_temperature

    @standard_temperature.setter
    def standard_temperature(self, value: float):
        """Standard temperature in K"""
        if value <= 0:
            raise ValueError("Standard temperature shall be positive")
        self._standard_temperature = value

    @property
    def standard_pressure(self) -> float:
        """Standard pressure in Pa"""
        return self._standard_pressure

    @standard_pressure.setter
    def standard_pressure(self, value: float):
        """Standard pressure in Pa"""
        if value <= 0:
            raise ValueError("Standard pressure shall be positive")
        self._standard_pressure = value

    def set_stp(
        self,
        *,
        temperature: float = DEFAULT_STANDARD_TEMPERATURE,
        pressure: float = DEFAULT_STANDARD_PRESSURE,
    ):
        """Set standard temperature (K) and pressure (Pa).

        Default values match ``reset()`` — 20 °C, 1 atm.
        """
        self.standard_temperature = temperature
        self.standard_pressure = pressure


# ── Global access ──────────────────────────────────────────────────

_default_env = Environment()
_env_var: contextvars.ContextVar[Environment] = contextvars.ContextVar("z_units_env")


def get_env() -> Environment:
    """Get the environment for the current context.

    Returns the thread/coroutine-local override if inside an ``stp()``
    or ``atm()`` block, otherwise the process-wide default instance.
    """
    return _env_var.get(_default_env)


# ── Context managers ───────────────────────────────────────────────


def _copy_env() -> Environment:
    """Create a copy of the current environment."""
    src = get_env()
    new = Environment.__new__(Environment)
    new._atmospheric_pressure = src._atmospheric_pressure
    new._standard_temperature = src._standard_temperature
    new._standard_pressure = src._standard_pressure
    return new


@contextmanager
def stp(
    *, temperature: float | None = None, pressure: float | None = None
) -> Generator[Environment, None, None]:
    """Temporarily override STP conditions for Sm³ conversions.

    Unspecified parameters inherit from the current environment.
    The override is reverted on exit — even if an exception is raised.
    Each context gets an isolated copy, safe for concurrent use.

    Examples
    --------
    >>> with stp(temperature=288.15):
    ...     flow = StandardGasFlow(100, "Sm3/h").to("Sm3/d")

    >>> with stp(temperature=273.15, pressure=1e5):
    ...     sub = Substance(1, "kmol").to("Sm3")
    """
    env = _copy_env()
    if temperature is not None:
        env.standard_temperature = temperature
    if pressure is not None:
        env.standard_pressure = pressure
    token = _env_var.set(env)
    try:
        yield env
    finally:
        _env_var.reset(token)


@contextmanager
def atm(pressure: float) -> Generator[Environment, None, None]:
    """Temporarily override atmospheric pressure for gauge conversions.

    The override is reverted on exit — even if an exception is raised.
    Each context gets an isolated copy, safe for concurrent use.

    Parameters
    ----------
    pressure : float
        Atmospheric pressure in Pa.

    Examples
    --------
    >>> with atm(95000):
    ...     p = Pressure(1.0, "MPag").to("MPa")
    """
    env = _copy_env()
    env.atmospheric_pressure = pressure
    token = _env_var.set(env)
    try:
        yield env
    finally:
        _env_var.reset(token)
