from math import isclose
from concurrent.futures import ThreadPoolExecutor

import pytest

from z_units import quantity as q
from z_units.environment import atm, get_env, stp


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


# ── stp() context manager ─────────────────────────────────────────


class TestSTPContext:
    def test_stp_overrides_temperature(self):
        f = q.MolarFlow(1, "Nm3/h")
        with stp(temperature=273.15):
            assert isclose(f.value, f.to("Sm3/h").value)

        # Restored to default (293.15 K) outside the block
        assert not isclose(f.value, f.to("Sm3/h").value)

    def test_stp_overrides_pressure(self):
        s = q.Substance(1)
        default_sm3 = s.to("Sm3").value
        with stp(pressure=1e5):
            modified_sm3 = s.to("Sm3").value
        assert not isclose(default_sm3, modified_sm3)
        # Restored outside
        assert isclose(s.to("Sm3").value, default_sm3)

    def test_stp_overrides_both(self):
        f = q.MolarFlow(1, "Nm3/h")
        with stp(temperature=273.15, pressure=101325):
            assert isclose(f.value, f.to("Sm3/h").value)

    def test_stp_restores_on_exception(self):
        env = get_env()
        original_temp = env.standard_temperature
        with pytest.raises(ValueError):
            with stp(temperature=288.15):
                assert env is not get_env()
                raise ValueError("boom")

        assert isclose(get_env().standard_temperature, original_temp)

    def test_stp_nesting(self):
        f = q.MolarFlow(1, "Nm3/h")
        with stp(temperature=273.15):
            inner_value = f.to("Sm3/h").value
            with stp(temperature=288.15):
                assert not isclose(f.to("Sm3/h").value, inner_value)
            # Inner context restored
            assert isclose(f.to("Sm3/h").value, inner_value)

    def test_stp_no_args_isolates(self):
        """stp() with no args creates an isolated copy."""
        env = get_env()
        original_temp = env.standard_temperature
        with stp() as local_env:
            local_env.standard_temperature = 250.0
            assert isclose(get_env().standard_temperature, 250.0)
        # Global is unaffected
        assert isclose(get_env().standard_temperature, original_temp)


# ── atm() context manager ─────────────────────────────────────────


class TestATMContext:
    def test_atm_overrides_atmospheric_pressure(self):
        p = q.Pressure(100, "kPa")
        with atm(50e3):
            assert isclose(p.to("kPag").value, 50)
        # Restored to default (101325)
        assert isclose(p.to("kPag").value, -1.325, rel_tol=1e-4)

    def test_atm_restores_on_exception(self):
        original = get_env().atmospheric_pressure
        with pytest.raises(RuntimeError):
            with atm(80000):
                raise RuntimeError("oops")
        assert isclose(get_env().atmospheric_pressure, original)

    def test_atm_validates_input(self):
        with pytest.raises(ValueError):
            with atm(-1):
                pass

    def test_stp_and_atm_combined(self):
        """stp() and atm() can be nested together."""
        f = q.MolarFlow(1, "Nm3/h")
        p = q.Pressure(200, "kPa")
        with stp(temperature=273.15), atm(50e3):
            assert isclose(f.value, f.to("Sm3/h").value)
            assert isclose(p.to("kPag").value, 150)


# ── Thread isolation ───────────────────────────────────────────────


class TestThreadIsolation:
    def test_stp_does_not_leak_across_threads(self):
        """Each thread's stp() override is invisible to other threads."""
        results = {}

        def worker(temp, label):
            with stp(temperature=temp):
                results[label] = get_env().standard_temperature

        with ThreadPoolExecutor(max_workers=2) as pool:
            fut_a = pool.submit(worker, 273.15, "a")
            fut_b = pool.submit(worker, 288.15, "b")
            fut_a.result()
            fut_b.result()

        assert isclose(results["a"], 273.15)
        assert isclose(results["b"], 288.15)

    def test_global_env_unaffected_by_thread_context(self):
        """Thread-local stp() doesn't modify the global default."""
        original = get_env().standard_temperature

        def worker():
            with stp(temperature=250.0):
                pass

        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(worker).result()

        assert isclose(get_env().standard_temperature, original)


# ── set_stp() default consistency ──────────────────────────────────


class TestSTPDefaults:
    def test_set_stp_no_args_matches_reset(self):
        """set_stp() with no arguments produces the same state as reset()."""
        env = get_env()
        env.set_stp()
        after_set = (env.standard_temperature, env.standard_pressure)
        env.reset()
        after_reset = (env.standard_temperature, env.standard_pressure)
        assert after_set == after_reset
