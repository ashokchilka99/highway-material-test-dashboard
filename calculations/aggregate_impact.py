def calculate_aggregate_impact(dry_mass, mass_passing):
    """AIV = (mass passing specified sieve / original dry sample mass) * 100."""
    if dry_mass is None or dry_mass <= 0:
        raise ValueError("Oven-dry sample mass must be greater than zero.")
    if mass_passing is None or mass_passing < 0:
        raise ValueError("Mass passing cannot be negative.")
    if mass_passing > dry_mass:
        raise ValueError("Mass passing cannot exceed the original sample mass.")
    return {"impact_value": mass_passing / dry_mass * 100, "dry_mass": dry_mass, "mass_passing": mass_passing}
