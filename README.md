# Electrical-consumption-analysis-and-forecasting
# Electricity consumption forecasting in Switzerland

## Question

Can we forecast Switzerland’s hourly electricity consumption for the next day?

## Data source

[Open Power System Data](https://data.open-power-system-data.org/time_series/2020-10-06/), `time_series_60min_singleindex.csv`, version 2020-10-06, column `CH_load_actual_entsoe_transparency` (MW).
Period: 01/01/2015 to 30/09/2020 (UTC dates). Checks and charts are in [donnees.md](https://www.google.com/search?q=donnees.md).

## Method

1. Data cleaning.
2. Analysis by hour, day, week, and month.
3. Baseline: consumption observed 168 hours earlier.
4. Model: `HistGradientBoostingRegressor` (scikit-learn). Inputs: hour, day of week, month, public holiday in Switzerland, consumption 24 h and 168 h earlier.
5. Training 2015–2017, validation 2018, test 2019.

The calendar follows Swiss time (`Europe/Zurich`). The forecast assumes it is made **after the end of the previous day**, using the available measurements. Lags are counted in elapsed hours. The day of the return to winter time is 25 hours long: to forecast its last hour, you must wait for the measurement of its first hour.

Validation on 2018 selected at most 15 leaves and 100 iterations (MAE of 271.07 MW). 2020 data is excluded from evaluation.

## Results on 2019

| Method | MAE (MW) | MAPE (%) |
| --- | --- | --- |
| Baseline | 401.95 | 6.36 |
| Model | 297.78 | 4.72 |

Across the 8,760 hours of 2019, the model reduces MAE by 25.9%. On August 1, MAE reaches 607.45 MW for the model and 1,524.71 MW for the baseline.

## App

From the project folder:

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py

```

Select a date in 2019 to display the three curves and the day’s errors. The app reads [previsions_2019.csv](https://www.google.com/search?q=previsions_2019.csv) directly. To regenerate this file from [conso_ch.csv](https://www.google.com/search?q=conso_ch.csv), run `python modele.py`.
