import altair as alt
import pandas as pd
import streamlit as st

from predictor import (
    ORIENTATIONS,
    STOREY_HEIGHTS,
    WINDOW_LAYOUTS,
    WINDOW_SHARES,
    building_shapes,
    load_data,
    predict_demand,
    train_models,
    yearly_cost,
)

# Starting values; users can change all of them in the app. Sources: README.
HEATING_SYSTEMS = {
    "Heat pump": {"energy": "electricity", "efficiency": 3.4},
    "Gas boiler": {"energy": "gas", "efficiency": 0.9},
    "Electric heater": {"energy": "electricity", "efficiency": 1.0},
}
DEFAULT_PRICES = {"electricity": 0.37, "gas": 0.12}
DEFAULT_COOLING_EFFICIENCY = 3.0
COLORS = {"Heating": "#f47230", "Cooling": "#257de0"}


@st.cache_data
def get_data():
    return load_data()


@st.cache_resource
def get_models():
    return train_models(get_data())


def euros(value: float) -> str:
    return f"€{value:,.0f}"


st.set_page_config(page_title="Energy cost predictor", page_icon="🏠")
st.title("What will heating and cooling your house cost?")
st.write(
    "Describe your house and enter your energy prices. A machine learning model "
    "estimates the yearly demand, and the app turns it into yearly costs."
)
st.info(
    "The model learned from simulated houses in **Athens, Greece**. In a colder place "
    "such as Germany, heating will cost clearly more and cooling less than shown here. "
    "Use the app to compare designs, not to plan a budget."
)

data = get_data()

st.subheader("Your house")
left, right = st.columns(2)
with left:
    floor_area = st.number_input("Floor area (m²)", 30, 500, 120, step=5)
    storeys = st.selectbox("Number of floors", list(STOREY_HEIGHTS))
    shapes = building_shapes(data, storeys)
    compactness = st.select_slider(
        "Compactness of the building",
        options=list(shapes.index),
        help="Higher means less outer surface for the same volume, like a cube. "
        "Lower means a long or angled building.",
        key=f"compactness_{storeys}",
    )
with right:
    orientation = st.selectbox("The house faces", list(ORIENTATIONS))
    window_share = st.selectbox(
        "Window area as a share of the floor area", list(WINDOW_SHARES), index=2
    )
    window_layout = st.selectbox(
        "Where most windows are",
        list(WINDOW_LAYOUTS),
        disabled=WINDOW_SHARES[window_share] == 0,
    )

st.subheader("Your energy")
left, right = st.columns(2)
with left:
    system = st.selectbox("Heating system", list(HEATING_SYSTEMS))
    energy = HEATING_SYSTEMS[system]["energy"]
    heating_efficiency = st.number_input(
        "Heat per kWh of energy bought",
        0.5,
        7.0,
        HEATING_SYSTEMS[system]["efficiency"],
        step=0.1,
        help="A heat pump delivers several kWh of heat per kWh of electricity "
        "(seasonal performance factor).",
        key=f"efficiency_{system}",
    )
    cooling_efficiency = st.number_input(
        "Cooling per kWh of electricity",
        1.0,
        10.0,
        DEFAULT_COOLING_EFFICIENCY,
        step=0.1,
    )
with right:
    electricity_price = st.number_input(
        "Electricity price (€ per kWh)",
        0.0,
        2.0,
        DEFAULT_PRICES["electricity"],
        step=0.01,
    )
    gas_price = st.number_input(
        "Gas price (€ per kWh)",
        0.0,
        2.0,
        DEFAULT_PRICES["gas"],
        step=0.01,
        disabled=energy != "gas",
    )

heating_price = gas_price if energy == "gas" else electricity_price


def costs_for(share: str):
    demand = predict_demand(
        get_models(), shapes.loc[compactness], orientation, share, window_layout
    )
    heating = yearly_cost(demand.heating, floor_area, heating_efficiency, heating_price)
    cooling = yearly_cost(
        demand.cooling, floor_area, cooling_efficiency, electricity_price
    )
    return demand, heating, cooling


demand, heating_cost, cooling_cost = costs_for(window_share)

st.subheader("Estimated cost per year")
total_col, heating_col, cooling_col = st.columns(3)
total_col.metric("Total", euros(heating_cost + cooling_cost))
heating_col.metric("Heating", euros(heating_cost))
cooling_col.metric("Cooling", euros(cooling_cost))
st.caption(
    f"Predicted demand: {demand.heating:.1f} kWh/m² for heating and "
    f"{demand.cooling:.1f} kWh/m² for cooling. For {floor_area} m² that is "
    f"{demand.heating * floor_area:,.0f} kWh of heat and "
    f"{demand.cooling * floor_area:,.0f} kWh of cooling per year."
)

st.subheader("How window size changes the cost")
rows = []
for share in WINDOW_SHARES:
    _, heating, cooling = costs_for(share)
    rows.append({"Windows": share, "Use": "Heating", "Cost": heating})
    rows.append({"Windows": share, "Use": "Cooling", "Cost": cooling})
comparison = pd.DataFrame(rows)
chart = (
    alt.Chart(comparison)
    .mark_bar(size=22, cornerRadiusEnd=4)
    .encode(
        y=alt.Y("Windows:N", sort=list(WINDOW_SHARES), title="Window share"),
        yOffset=alt.YOffset("Use:N", sort=list(COLORS)),
        x=alt.X("Cost:Q", title="€ per year", axis=alt.Axis(tickCount=5)),
        color=alt.Color(
            "Use:N",
            sort=list(COLORS),
            scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values())),
            legend=alt.Legend(orient="top", title=None),
        ),
        tooltip=[
            "Windows",
            "Use",
            alt.Tooltip("Cost:Q", format=",.0f", title="€ per year"),
        ],
    )
    .properties(height=alt.Step(26))
)
st.altair_chart(chart)
with st.expander("Show as table"):
    table = comparison.pivot(index="Windows", columns="Use", values="Cost")
    table = table.loc[list(WINDOW_SHARES), list(COLORS)]
    table["Total"] = table.sum(axis=1)
    st.dataframe(table.style.format("€{:,.0f}"))

with st.expander("How this is calculated, and its limits"):
    st.markdown(
        """
**Cost = predicted demand × floor area ÷ efficiency × energy price**

- The model knows 12 building shapes, all simulated with the same volume, the same
  insulation and seven residents. Your own insulation and habits are not considered.
- The study does not state the unit of its results. This app reads them as kWh per m²
  of floor area and year.
- Hot water, household electricity, basic charges and purchase costs are not included.

Data: Tsanas & Xifara (2012), [Energy Efficiency](https://doi.org/10.24432/C51307),
UCI Machine Learning Repository, CC BY 4.0.
"""
    )
