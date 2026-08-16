"""Editable specification configuration.

Limits are intentionally unset until the project owner verifies the applicable
contract, material grade, and edition of the governing standard.
"""

SPECIFICATIONS = {
    "sieve_analysis": {
        "min": None,
        "max": None,
        "standard": "Not configured — enter the applicable grading specification",
        "notes": "Limits depend on material type, layer, and project specification.",
    },
    "aggregate_impact": {
        "min": None,
        "max": None,
        "standard": "Not configured — verify the applicable aggregate impact standard",
        "notes": "A lower impact value generally indicates greater toughness; no limit is assumed.",
    },
    "cbr": {
        "min": None,
        "max": None,
        "standard": "Not configured — verify the applicable CBR standard and design requirement",
        "notes": "CBR acceptance depends on layer, soaked/unsoaked condition, and project requirement.",
    },
    "bitumen_penetration": {
        "min": None,
        "max": None,
        "standard": "Not configured — verify binder grade and test standard",
        "notes": "Penetration limits depend on binder grade and test conditions.",
    },
    "bitumen_ductility": {
        "min": None,
        "max": None,
        "standard": "Not configured — verify binder grade and test standard",
        "notes": "Ductility requirements depend on binder grade and test conditions.",
    },
    "bitumen_softening_point": {
        "min": None,
        "max": None,
        "standard": "Not configured — verify binder grade and test standard",
        "notes": "Softening-point requirements depend on binder grade and test conditions.",
    },
}


def get_specification(test_key: str) -> dict:
    """Return a copy so the UI cannot accidentally mutate global settings."""
    return dict(SPECIFICATIONS.get(test_key, {}))
