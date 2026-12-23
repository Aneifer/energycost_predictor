# Model, assumptions and limits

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
