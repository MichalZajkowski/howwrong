"""HydroErr ignores `replace_inf` unless `replace_nan` is given as well."""
import warnings

import HydroErr
import numpy as np

warnings.filterwarnings("ignore")
simulated, observed = [1, 3, 2, 4], [1, 2, np.inf, 4]
print("replace_inf=0.0 alone                ", round(HydroErr.lm_index(simulated, observed, replace_inf=0.0), 3), " the row was removed")
print("replace_nan=0.0 and replace_inf=0.0  ", round(HydroErr.lm_index(simulated, observed, replace_nan=0.0, replace_inf=0.0), 3), " the value was replaced")
