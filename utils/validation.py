import numpy as np


def parse_number_list(text, label="values"):
    """Parse comma/newline/space-separated numbers with friendly errors."""
    if text is None or not str(text).strip():
        raise ValueError(f"Enter at least one value for {label}.")
    try:
        values = [float(item) for item in str(text).replace(",", " ").split()]
    except ValueError as exc:
        raise ValueError(f"{label.title()} must contain numbers only.") from exc
    if not values or not all(np.isfinite(values)):
        raise ValueError(f"{label.title()} contains an invalid number.")
    return values


def evaluate_specification(value, specification):
    if value is None or not specification or (specification.get("min") is None and specification.get("max") is None):
        return "NOT CONFIGURED"
    minimum, maximum = specification.get("min"), specification.get("max")
    return "PASS" if (minimum is None or value >= minimum) and (maximum is None or value <= maximum) else "FAIL"
