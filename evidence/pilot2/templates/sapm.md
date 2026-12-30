# What `sapm` promises

| | |
|---|---|
| Purpose | Five points on the current-voltage curve of a solar module |
| Inputs | effective_irradiance, W/m2. temp_cell, °C. module, the published coefficients of the module |
| Output | i_sc, i_mp, i_x, i_xx in A, v_oc, v_mp in V, p_mp in W |
| Formula | E = effective_irradiance / 1000, D = temp_cell - 25, d = N k (temp_cell + 273.15) / q, S = Cells_in_Series. i_sc = Isco E (1 + Aisc D). i_mp = Impo (C0 E + C1 E^2) (1 + Aimp D). v_oc = Voco + S d ln(E) + (Bvoco + Mbvoc (1 - E)) D. v_mp = Vmpo + C2 S d ln(E) + C3 S (d ln(E))^2 + (Bvmpo + Mbvmp (1 - E)) D. p_mp = i_mp v_mp. i_x = IXO (C4 E + C5 E^2) (1 + Aisc D). i_xx = IXXO (C6 E + C7 E^2) (1 + Aimp D) |
| Source | King, Boyson and Kratochvil 2004, SAND2004-3535 |
| Valid range | Not limited in the function |
| Known value | At 1000 W/m2 and 25 °C the currents and voltages equal the reference values of the module |
| Special cases | No light: currents 0, voltages 0 |
| Good enough | 0.1% |
