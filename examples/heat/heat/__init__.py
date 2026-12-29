"""A tiny package with one mistake in it. The tests next to it are green."""
import math


def saturation_vapour_pressure(t_c: float) -> float:
    """Saturation vapour pressure over water, in hPa.

    Magnus formula from the WMO Guide to Instruments and Methods of Observation (WMO-No. 8):
    6.112 * exp(17.62 * t / (243.12 + t)), with t in degrees Celsius, for -45 to 60 degrees.
    """
    return 6.112 * math.exp(17.62 * t_c / (234.12 + t_c))


def vapour_pressure(t_c: float, humidity: float) -> float:
    """Vapour pressure in hPa from the temperature in degrees Celsius and the relative humidity in percent."""
    return humidity / 100 * saturation_vapour_pressure(t_c)


def feels_dry(t_c: float, humidity: float) -> bool:
    """True below 7 hPa of vapour pressure."""
    return vapour_pressure(t_c, humidity) < 7
