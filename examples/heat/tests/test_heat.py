"""Tests of the kind an AI tool writes after reading the code. All of them pass."""
import math

from heat import feels_dry, saturation_vapour_pressure, vapour_pressure


def test_saturation_vapour_pressure():
    t = 20.0
    expected = 6.112 * math.exp(17.62 * t / (234.12 + t))
    assert math.isclose(saturation_vapour_pressure(t), expected)


def test_vapour_pressure_is_positive_and_grows_with_humidity():
    assert 0 < vapour_pressure(20.0, 30.0) < vapour_pressure(20.0, 60.0)


def test_feels_dry():
    assert feels_dry(20.0, 10.0)
    assert not feels_dry(20.0, 90.0)
