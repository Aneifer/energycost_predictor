from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parent.parent / "energy_app.py")


@pytest.fixture
def app():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    return at


def widget(widgets, label):
    return next(w for w in widgets if w.label == label)


def cost(at, label):
    return int(widget(at.metric, label).value.replace("€", "").replace(",", ""))


def test_doubling_the_floor_area_doubles_the_cost(app):
    before = cost(app, "Total")
    widget(app.number_input, "Floor area (m²)").set_value(240).run()
    assert cost(app, "Total") == pytest.approx(2 * before, abs=2)


def test_cost_follows_the_model_prediction(app):
    before = cost(app, "Heating")
    widget(app.selectbox, "Window area as a share of the floor area").select(
        "None"
    ).run()
    assert not app.exception
    assert cost(app, "Heating") < before


@pytest.mark.parametrize("system", ["Gas boiler", "Electric heater"])
def test_other_heating_systems(app, system):
    widget(app.selectbox, "Heating system").select(system).run()
    assert not app.exception
    assert cost(app, "Heating") > 0


def test_gas_price_only_changes_gas_heating(app):
    widget(app.selectbox, "Heating system").select("Gas boiler").run()
    heating, cooling = cost(app, "Heating"), cost(app, "Cooling")
    widget(app.number_input, "Gas price (€ per kWh)").set_value(0.24).run()
    assert cost(app, "Heating") == pytest.approx(2 * heating, abs=2)
    assert cost(app, "Cooling") == cooling


def test_two_floors(app):
    widget(app.selectbox, "Number of floors").select("Two").run()
    assert not app.exception
