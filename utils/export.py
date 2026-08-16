import json
import pandas as pd


def results_to_csv(results):
    """Flatten session result records to a downloadable CSV payload."""
    rows = []
    for result in results:
        row = dict(result)
        for key in ("observations", "calculated", "specification"):
            if isinstance(row.get(key), (dict, list)):
                row[key] = json.dumps(row[key], default=str)
        rows.append(row)
    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8")
