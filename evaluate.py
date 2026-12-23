"""Measure how well the models predict data they have not seen.

Run with: python evaluate.py
"""

from sklearn.metrics import (
    mean_absolute_error,
    mean_absolute_percentage_error,
    r2_score,
)
from sklearn.model_selection import KFold, LeaveOneGroupOut, cross_val_predict

from predictor import FEATURES, TARGETS, load_data, new_model


def evaluate() -> list[dict]:
    data = load_data()
    # Surface area is unique per building shape, so it identifies the shape.
    checks = {
        "known shapes (10-fold)": (
            KFold(n_splits=10, shuffle=True, random_state=42),
            None,
        ),
        "unknown shape (leave one out)": (LeaveOneGroupOut(), data["X2"]),
    }
    results = []
    for target, column in TARGETS.items():
        for check, (splitter, groups) in checks.items():
            predicted = cross_val_predict(
                new_model(), data[FEATURES], data[column], groups=groups, cv=splitter
            )
            results.append(
                {
                    "target": target,
                    "check": check,
                    "mae": mean_absolute_error(data[column], predicted),
                    "mape_percent": 100
                    * mean_absolute_percentage_error(data[column], predicted),
                    "r2": r2_score(data[column], predicted),
                }
            )
    return results


if __name__ == "__main__":
    for row in evaluate():
        print(
            f"{row['target']:8} {row['check']:30} "
            f"MAE {row['mae']:.2f}  MAPE {row['mape_percent']:.1f} %  R² {row['r2']:.3f}"
        )
