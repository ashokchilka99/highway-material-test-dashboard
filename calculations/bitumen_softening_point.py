import numpy as np


def calculate_softening_point(readings):
    values = np.asarray(readings, dtype=float)
    if values.size < 2 or not np.all(np.isfinite(values)) or np.any(values < 0):
        raise ValueError("Enter at least two non-negative softening-point readings.")
    return {"readings": values.tolist(), "mean": float(values.mean()), "difference": float(values.max() - values.min())}
