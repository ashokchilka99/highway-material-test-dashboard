import numpy as np
import pandas as pd


def calculate_sieve_analysis(sieve_sizes, masses_retained, total_sample_mass):
    """Calculate retained, cumulative retained, and passing percentages."""
    if total_sample_mass is None or total_sample_mass <= 0:
        raise ValueError("Total sample mass must be greater than zero.")
    if len(sieve_sizes) != len(masses_retained) or not sieve_sizes:
        raise ValueError("Provide one mass value for every sieve size.")
    sizes = np.asarray(sieve_sizes, dtype=float)
    masses = np.asarray(masses_retained, dtype=float)
    if not np.all(np.isfinite(sizes)) or not np.all(np.isfinite(masses)):
        raise ValueError("Sieve sizes and masses must be numeric.")
    if np.any(sizes <= 0) or np.any(masses < 0):
        raise ValueError("Sieve sizes must be positive and masses cannot be negative.")
    retained_total = float(masses.sum())
    if retained_total > total_sample_mass * 1.001:
        raise ValueError("Total retained mass cannot exceed the sample mass.")
    pct_retained = masses / total_sample_mass * 100
    cumulative = np.cumsum(pct_retained)
    passing = 100 - cumulative
    passing[np.abs(passing) < 1e-10] = 0
    result = pd.DataFrame({
        "Sieve size (mm)": sizes,
        "Mass retained (g)": masses,
        "% retained": pct_retained,
        "Cumulative % retained": cumulative,
        "% passing": passing,
    })
    return {"table": result, "retained_total": retained_total, "mass_difference": total_sample_mass - retained_total}
