from ucimlrepo import fetch_ucirepo

TARGETS = ("Heating_Load", "Cooling_Load")


def load_data(target=None):
    """Download the dataset with readable column names.

    Returns features and both targets, or only the given target.
    """
    if target is not None and target not in TARGETS:
        raise ValueError(f"Unknown target {target!r}, expected one of {TARGETS}")

    dataset = fetch_ucirepo(id=242)
    names = {
        row["name"]: row["description"].replace(" ", "_")
        for _, row in dataset.variables.iterrows()
    }
    X = dataset.data.features.rename(columns=names)
    y = dataset.data.targets.rename(columns=names)
    return X, y if target is None else y[[target]]
