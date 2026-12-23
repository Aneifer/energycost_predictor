import pytest

from evaluate import evaluate
from predictor import (
    STOREY_HEIGHTS,
    building_shapes,
    load_data,
    predict_demand,
    train_models,
    yearly_cost,
)


@pytest.fixture(scope="module")
def data():
    return load_data()


@pytest.fixture(scope="module")
def models(data):
    return train_models(data)


def test_dataset_is_complete(data):
    assert data.shape == (768, 10)
    assert not data.isna().any().any()


@pytest.mark.parametrize("storeys", STOREY_HEIGHTS)
def test_shapes_are_geometrically_possible(data, storeys):
    shapes = building_shapes(data, storeys)
    assert len(shapes) == 6
    # Surface = walls + roof + floor slab.
    assert (shapes["X2"] == shapes["X3"] + 2 * shapes["X4"]).all()


def test_prediction_matches_simulated_house(data, models):
    shape = building_shapes(data, "Two").loc[0.98]
    demand = predict_demand(models, shape, "North", "10 %", "Evenly on all sides")
    assert demand.heating == pytest.approx(24.58, abs=1)
    assert demand.cooling == pytest.approx(26.47, abs=1)


def test_layout_is_ignored_without_windows(data, models):
    shape = building_shapes(data, "One").iloc[0]
    results = {
        predict_demand(models, shape, "South", "None", layout)
        for layout in ("Evenly on all sides", "Mostly west")
    }
    assert len(results) == 1


def test_yearly_cost():
    # 30 kWh/m² × 100 m² = 3000 kWh of heat; ÷ 3 = 1000 kWh bought; × 0.40 € = 400 €
    assert yearly_cost(30, 100, 3, 0.40) == pytest.approx(400)


def test_yearly_cost_rejects_zero_efficiency():
    with pytest.raises(ValueError):
        yearly_cost(30, 100, 0, 0.40)


def test_accuracy_on_unseen_rows():
    for row in evaluate():
        if row["check"].startswith("known"):
            assert row["mape_percent"] < 3
