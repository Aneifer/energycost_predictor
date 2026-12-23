# Energy cost predictor

_Updated: 23 December 2026_

A small [Streamlit](https://streamlit.io) app that estimates what heating and cooling a
house costs per year. You enter the house, the heating system and your energy prices.
Two XGBoost models predict the demand, and the app turns it into euros.

[Open the app](https://energycostpredictor.streamlit.app/)

The models learned from houses simulated in Athens. Use the app to compare designs, not to
plan a budget. [Model, assumptions and limits](docs/model.md) has the details.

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

## Files

| File | Purpose |
|---|---|
| `energy_app.py` | The app |
| `predictor.py` | Data, models and cost formula |
| `evaluate.py` | Accuracy check |
| `tests/` | Automated tests |
| `docs/model.md` | Cost formula, accuracy and limits |
| `notebooks/`, `utils.py` | Earlier experiments with both models |

To run the tests: `pip install -r requirements-dev.txt`, then `pytest`.
