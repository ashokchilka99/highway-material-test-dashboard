import numpy as np
import pandas as pd


def calculate_cbr(penetrations, loads, standard_loads=None):
    """Interpolate loads at target penetrations and report CBR percentages.

    CBR (%) = measured load / reference load * 100. Reference loads must be
    supplied from the verified method/configuration; no constants are assumed.
    """
    if len(penetrations) != len(loads) or len(penetrations) < 2:
        raise ValueError("Provide at least two penetration/load observations.")
    x, y = np.asarray(penetrations, dtype=float), np.asarray(loads, dtype=float)
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)) or np.any(x < 0) or np.any(y < 0):
        raise ValueError("Penetrations and loads must be finite and non-negative.")
    order = np.argsort(x)
    x, y = x[order], y[order]
    if len(np.unique(x)) != len(x):
        raise ValueError("Penetration values must be unique.")
    targets = [2.5, 5.0]
    interpolated = {target: float(np.interp(target, x, y)) if x[0] <= target <= x[-1] else None for target in targets}
    cbr = {}
    if standard_loads:
        for target, reference in standard_loads.items():
            if interpolated.get(float(target)) is not None and reference and reference > 0:
                cbr[float(target)] = interpolated[float(target)] / reference * 100
    curve = pd.DataFrame({"Penetration (mm)": x, "Load": y})
    return {"curve": curve, "loads_at_targets": interpolated, "cbr": cbr}
