# What `clo_dynamic_iso` promises

| | |
|---|---|
| Purpose | Clothing insulation of a person who moves, calculated from the insulation measured at rest |
| Inputs | clo insulation at rest, clo. met metabolic rate, met (1 met = 58.15 W/m2). v air speed, m/s. i_a insulation of the surface air layer, clo, default 0.7 |
| Output | Dynamic intrinsic insulation I_cl,r, clo |
| Formula | f_cl = 1 + 0.28 clo. I_T = clo + i_a / f_cl. Relative air speed v_r = v + 0.3 (met - 1) if met > 1, else v. Walking speed, when it is not known, v_w = 0.0052 (M - 58) with M the metabolic rate in W/m2, limited to 0 to 0.7 m/s. k_cl = exp(-0.281 (v_r - 0.15) + 0.044 (v_r - 0.15)^2 - 0.492 v_w + 0.176 v_w^2). k_a = exp(-0.533 (v_r - 0.15) + 0.069 (v_r - 0.15)^2 - 0.462 v_w + 0.201 v_w^2). I_a,r = i_a k_a. I_T,r = I_T k_cl if clo > 0.6, else ((0.6 - clo) I_a,r + clo I_T k_cl) / 0.6. Result: I_cl,r = I_T,r - I_a,r / f_cl |
| Source | ISO 7730, Annex C, taken from ISO 9920:2007 |
| Valid range | Not limited in the function |
| Known value | None at hand |
| Special cases | clo = 0: I_T,r = I_a,r |
| Good enough | 0.01 clo |
