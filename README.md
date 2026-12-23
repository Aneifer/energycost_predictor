# Energy cost predictor

A small [Streamlit](https://streamlit.io) app that estimates what heating and cooling a
house costs per year. You enter the house, the heating system and your energy prices.
Two XGBoost models predict the demand, and the app turns it into euros.

[Open the app](https://energycostpredictor.streamlit.app/)

## Run it locally

Needs Python 3.11 or newer.

```bash
git clone https://github.com/Aneifer/energycost_predictor.git
cd energycost_predictor
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run energy_app.py
```

## How the cost is calculated

```
cost = predicted demand (kWh/m²) × floor area (m²) ÷ efficiency × energy price (€/kWh)
```

All starting values can be changed in the app:

| Value | Start | Source |
|---|---|---|
| Electricity price | €0.37 per kWh | [BDEW, 2026 average: 37.3 ct](https://www.bdew.de/presse/pressemappen/strompreis/) |
| Gas price | €0.12 per kWh | [Destatis, first half of 2026: 11.58 ct](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Erdgas-Strom-DurchschnittsPreise/_inhalt.html) |
| Heat pump efficiency | 3.4 | [Fraunhofer ISE field test, air-source average](https://www.ise.fraunhofer.de/content/dam/ise/de/documents/presseinformationen/2025/3025_ISE_PI_Waermepumpen-heizen-auch-im-Altbau-klimafreundlich.pdf) |
| Gas boiler efficiency | 0.9 | Assumption |
| Cooling efficiency | 3.0 | Assumption |

## Data

The [Energy Efficiency dataset](https://archive.ics.uci.edu/dataset/242/energy+efficiency)
has 768 simulated houses with 8 features and 2 targets, heating load (Y1) and cooling
load (Y2). It comes from this study:

> A. Tsanas, A. Xifara (2012): *Accurate quantitative estimation of energy performance of
> residential buildings using statistical machine learning tools.* Energy and Buildings, 49.
> ([PDF](https://tarjomefa.com/wp-content/uploads/2017/04/6453-English-TarjomeFa.pdf))

A copy is in `data/energy_efficiency.csv`, so the app works without a download.
License of the data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
[doi.org/10.24432/C51307](https://doi.org/10.24432/C51307).

## How accurate is it?

`python evaluate.py` tests the models on rows they did not see during training:

| Test | Heating, mean error | Cooling, mean error |
|---|---|---|
| Building shape is known, other features vary | 0.20 (1.0 %) | 0.46 (1.7 %) |
| Building shape is completely new | 4.97 (19.6 %) | 5.38 (20.3 %) |

The data contains only 12 building shapes. The models are very good within these shapes
and poor outside them. That is why the app lets you choose one of the 12 shapes instead of
typing in any wall or roof area.

## Limits

- **Climate:** All houses were simulated in Athens. In colder places heating costs more and
  cooling costs less.
- **Building:** All houses share the same volume (771.75 m³), materials and insulation, and
  have seven residents.
- **Unit:** The study does not name the unit of the two loads. This project reads them as
  kWh per m² of floor area and year. The authors' institute describes them as
  [the energy required throughout the year](https://www.maths.ox.ac.uk/node/836). The
  "per m²" part is an assumption.
- **Not included:** Hot water, household electricity, basic charges and purchase costs.
  The data gives a yearly demand and not a peak load, so the app does not suggest how many
  heat pumps or air conditioners to buy.

## Files

| File | Purpose |
|---|---|
| `energy_app.py` | The app |
| `predictor.py` | Data, models and cost formula |
| `evaluate.py` | Accuracy check |
| `tests/` | Automated tests |
| `notebooks/` | Earlier experiments with both models |

To run the tests: `pip install -r requirements-dev.txt`, then `pytest`.
