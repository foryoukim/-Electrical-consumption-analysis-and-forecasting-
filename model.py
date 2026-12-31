"""Swiss hourly forecast, with chronological selection on 2018."""

from itertools import product
from pathlib import Path

import holidays
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error


def main():
    df = pd.read_csv(Path(__file__).with_name("conso_ch.csv"))
    df.index = pd.to_datetime(df["utc_timestamp"], utc=True).dt.tz_convert("Europe/Zurich")
    charge = df["CH_load_actual_entsoe_transparency"].sort_index().loc["2015":"2019"]
    if not charge.index.is_unique:
        raise ValueError("Duplicate timestamps.")
    dates = charge.index
    feries = holidays.country_holidays("CH", years=range(2015, 2020))
    x = pd.DataFrame({
        "heure": dates.hour,
        "jour_semaine": dates.day_of_week,
        "mois": dates.month,
        "ferie": [jour in feries for jour in dates.date],
    }, index=dates)
    for h in (24, 168):
        x[f"charge_{h}h"] = charge.shift(freq=pd.Timedelta(hours=h))

    entrainement = x.loc["2015":"2017"].dropna()
    validation = x.loc["2018"]
    meilleur_score = float("inf")
    for feuilles, iterations in product((15, 31), (100, 250)):
        candidat = HistGradientBoostingRegressor(
            max_leaf_nodes=feuilles, max_iter=iterations, learning_rate=0.08,
            early_stopping=False, random_state=42,
        )
        candidat.fit(entrainement, charge.loc[entrainement.index])
        score = mean_absolute_error(charge.loc["2018"], candidat.predict(validation))
        print(f"2018 | {feuilles} leaves, {iterations} iterations | MAE {score:.3f} MW")
        if score < meilleur_score:
            meilleur_score = score
            modele = candidat

    test = x.loc["2019"]
    attendues = pd.date_range("2019-01-01", "2020-01-01", freq="h",
                              tz="Europe/Zurich", inclusive="left")
    if not test.index.equals(attendues) or test.isna().any().any():
        raise ValueError("Comparison requires all 8,760 hours and their lags.")
    reel = charge.loc[test.index]
    aout = (test.index.month == 8) & (test.index.day == 1)
    print(f"Selected settings: {modele.max_leaf_nodes} leaves, {modele.max_iter} iterations")
    previsions = pd.DataFrame({
        "reel_mw": reel, "reference_mw": test["charge_168h"], "modele_mw": modele.predict(test),
    })
    for nom, prevu in [("Baseline", previsions["reference_mw"]), ("Model", previsions["modele_mw"])]:
        mae = mean_absolute_error(reel, prevu)
        mape = 100 * mean_absolute_percentage_error(reel, prevu)
        mae_aout = mean_absolute_error(reel[aout], prevu[aout])
        print(f"{nom} | MAE {mae:.4f} MW | MAPE {mape:.4f} % | August 1 {mae_aout:.4f} MW")
    previsions.index = previsions.index.tz_convert("UTC")
    previsions.to_csv(Path(__file__).with_name("previsions_2019.csv"),
                      index_label="utc_timestamp", date_format="%Y-%m-%dT%H:%M:%SZ")


if __name__ == "__main__":
    main()
