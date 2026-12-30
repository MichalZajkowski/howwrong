# What `adaptive_en` promises

| | |
|---|---|
| Purpose | Comfort temperature and comfort ranges in buildings without mechanical cooling, from the outdoor temperature of the last days |
| Inputs | tdb air temperature, tr mean radiant temperature and t_running_mean running mean of the outdoor temperature, °C. v air speed, m/s. With units="IP": °F and ft/s |
| Output | An object with the comfort temperature `tmp_cmf`, the limits of the categories I, II and III and whether each is met |
| Formula | tmp_cmf = 0.33 t_running_mean + 18.8. Upper limits: +2, +3, +4 °C for I, II, III, plus the effect of air movement. Lower limits: -3, -4, -5 °C. Effect of air movement if the operative temperature is 25 °C or more: 1.2 °C from 0.6 m/s, 1.8 °C from 0.9 m/s, 2.2 °C from 1.2 m/s, else 0. Operative temperature: (tdb sqrt(10 v) + tr) / (1 + sqrt(10 v)) |
| Source | EN 16798-1:2019, Annex B |
| Valid range | t_running_mean from 10 to 30 °C. Outside: NaN, unless limit_inputs=False |
| Known value | None at hand |
| Special cases | None |
| Good enough | 0.1 °C |
