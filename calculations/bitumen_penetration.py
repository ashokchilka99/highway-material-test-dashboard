import numpy as np


def calculate_penetration(readings, temperature=None):
    values = np.asarray(readings, dtype=float)
    if values.size == 0 or not np.all(np.isfinite(values)) or np.any(values < 0):
        raise ValueError("Enter one or more non-negative penetration readings.")
    return {"readings": values.tolist(), "mean": float(values.mean()), "range": float(values.max() - values.min()), "temperature": temperature}
