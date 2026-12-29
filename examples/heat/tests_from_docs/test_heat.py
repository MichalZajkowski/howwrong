"""Tests written from the description alone. The expected values were calculated by hand from the WMO formula."""
import pytest

from heat import saturation_vapour_pressure, vapour_pressure


@pytest.mark.parametrize(("t_c", "hpa"), [(0.0, 6.112), (20.0, 23.33), (40.0, 73.67), (-20.0, 1.260)])
def test_wmo_formula(t_c, hpa):
    assert saturation_vapour_pressure(t_c) == pytest.approx(hpa, rel=1e-3)


def test_half_the_humidity_is_half_the_pressure():
    assert vapour_pressure(20.0, 50.0) == pytest.approx(vapour_pressure(20.0, 100.0) / 2)
