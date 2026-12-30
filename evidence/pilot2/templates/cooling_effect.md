# What `cooling_effect` promises

| | |
|---|---|
| Purpose | How much cooler moving air feels, expressed as a difference in temperature |
| Inputs | tdb air temperature and tr mean radiant temperature, °C. vr relative air speed, m/s. rh relative humidity, %. met and wme, met. clo, clo. With units="IP": tdb and tr in °F, vr in ft/s |
| Output | An object with `ce`, a temperature difference in °C (in °F with units="IP") |
| Formula | CE is the value that gives SET(tdb - CE, tr - CE, 0.1 m/s, rh, met, clo) = SET(tdb, tr, vr, rh, met, clo), where SET is the standard effective temperature. Conversions: 1 m/s = 3.281 ft/s, temperature t °F = (t °C) * 1.8 + 32, temperature difference 1 °C = 1.8 °F |
| Source | ASHRAE Standard 55-2020, elevated air speed |
| Valid range | vr above 0.1 m/s. At or below 0.1 m/s the result is 0 |
| Known value | None at hand |
| Special cases | None |
| Good enough | 0.1 °C |
