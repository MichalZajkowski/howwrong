# What `solar_gain` promises

| | |
|---|---|
| Purpose | Solar heat on a person indoors, as effective radiant field (ERF) and as increase of the mean radiant temperature |
| Inputs | sol_altitude, height of the sun above the horizon, degrees. sharp, horizontal angle between the sun and the front of the person, degrees. sol_radiation_dir, direct beam, W/m2. sol_transmittance, f_svv, f_bes, asw and floor_reflectance, fractions. posture "sitting", "standing" or "supine" |
| Output | An object with `erf` in W/m2 and `delta_mrt` in °C |
| Formula | I_dir = sol_radiation_dir, I_diff = 0.2 I_dir, T = sol_transmittance. E_diff = 0.5 f_eff f_svv T I_diff. E_dir = f_eff f_p T f_bes I_dir. E_refl = 0.5 f_eff f_svv T (I_dir sin(sol_altitude) + I_diff) floor_reflectance. ERF = (asw / 0.95) (E_diff + E_dir + E_refl). delta_mrt = ERF / (6 f_eff). f_eff = 0.696 sitting, 0.725 standing or lying. f_p comes from the table for the posture by sol_altitude and sharp. For a person lying down it is read from the table for standing, with both angles turned to the axis of the body |
| Source | ASHRAE Standard 55-2020, Appendix C |
| Valid range | sol_altitude 0 to 90, sharp 0 to 180 degrees |
| Known value | None at hand |
| Special cases | f_bes = 0: only E_diff and E_refl remain |
| Good enough | 0.1 W/m2 and 0.1 °C |
