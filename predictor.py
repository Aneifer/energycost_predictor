"""Heating and cooling demand model plus the cost calculation used by the app."""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from xgboost import XGBRegressor

DATA_FILE = Path(__file__).parent / "data" / "energy_efficiency.csv"
FEATURES = ["X1", "X2", "X3", "X4", "X5", "X6", "X7", "X8"]
TARGETS = {"heating": "Y1", "cooling": "Y2"}

# Codes used in the dataset (Tsanas & Xifara, 2012).
STOREY_HEIGHTS = {"One": 3.5, "Two": 7.0}
ORIENTATIONS = {"North": 2, "East": 3, "South": 4, "West": 5}
WINDOW_SHARES = {"None": 0.0, "10 %": 0.10, "25 %": 0.25, "40 %": 0.40}
WINDOW_LAYOUTS = {
    "Evenly on all sides": 1,
    "Mostly north": 2,
    "Mostly east": 3,
    "Mostly south": 4,
    "Mostly west": 5,
}
NO_WINDOWS_LAYOUT = 0


@dataclass(frozen=True)
class Demand:
    """Yearly demand in kWh per m² of floor area."""

    heating: float
    cooling: float


def load_data() -> pd.DataFrame:
    return pd.read_csv(DATA_FILE)


def new_model() -> XGBRegressor:
    return XGBRegressor(objective="reg:squarederror", n_estimators=100, random_state=42)


def train_models(data: pd.DataFrame) -> dict[str, XGBRegressor]:
    return {
        name: new_model().fit(data[FEATURES], data[column])
        for name, column in TARGETS.items()
    }


def building_shapes(data: pd.DataFrame, storeys: str) -> pd.DataFrame:
    """Return the simulated shapes for a number of storeys, most compact first.

    Surface, wall and roof area depend on each other, so the app offers these
    real combinations instead of letting users mix impossible ones.
    """
    shapes = data.loc[
        data["X5"] == STOREY_HEIGHTS[storeys], ["X1", "X2", "X3", "X4", "X5"]
    ]
    return (
        shapes.drop_duplicates()
        .sort_values("X1", ascending=False)
        .set_index("X1", drop=False)
    )


def predict_demand(
    models: dict[str, XGBRegressor],
    shape: pd.Series,
    orientation: str,
    window_share: str,
    window_layout: str,
) -> Demand:
    share = WINDOW_SHARES[window_share]
    layout = WINDOW_LAYOUTS[window_layout] if share > 0 else NO_WINDOWS_LAYOUT
    row = pd.DataFrame(
        [
            {
                **shape[["X1", "X2", "X3", "X4", "X5"]].to_dict(),
                "X6": ORIENTATIONS[orientation],
                "X7": share,
                "X8": layout,
            }
        ]
    )[FEATURES]
    return Demand(
        heating=float(models["heating"].predict(row)[0]),
        cooling=float(models["cooling"].predict(row)[0]),
    )


def yearly_cost(
    demand_per_m2: float, floor_area: float, efficiency: float, price_per_kwh: float
) -> float:
    """Cost in € per year.

    `efficiency` is the heat or cold delivered per kWh bought: about 0.9 for a
    gas boiler, 3.4 for an air-source heat pump.
    """
    if efficiency <= 0:
        raise ValueError("efficiency must be greater than 0")
    return demand_per_m2 * floor_area / efficiency * price_per_kwh
