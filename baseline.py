"""Evaluation of the 168-hour forecast over the Swiss calendar year 2019."""

from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt


DOSSIER = Path(__file__).resolve().parent
FUSEAU = "Europe/Zurich"


def main():
    donnees = pd.read_csv(DOSSIER / "conso_ch.csv")
    donnees.index = pd.to_datetime(donnees["utc_timestamp"], utc=True)
    charge = donnees["CH_load_actual_entsoe_transparency"].sort_index()
    if not charge.index.is_unique:
        raise ValueError("Multiple measurements for the same timestamp.")

    heures = pd.date_range("2019-01-01", "2020-01-01", freq="h", tz=FUSEAU, inclusive="left")
    reel = charge.reindex(heures)
    prevu = charge.shift(freq=pd.Timedelta(hours=168)).reindex(heures)
    if reel.isna().any() or prevu.isna().any() or (reel <= 0).any():
        raise ValueError("Check measurements and forecasts before computing errors.")

    erreur = (reel - prevu).abs()
    mae = erreur.mean()
    mape = (erreur / reel).mean() * 100
    par_jour = erreur.resample("D").mean()
    pire_jour = par_jour.idxmax()
    print(f"{len(reel)} hours | MAE {mae:.4f} MW | MAPE {mape:.4f} %")
    print(f"Max daily MAE: {pire_jour:%Y-%m-%d}, {par_jour.max():.2f} MW")

    # Show the calendar week of the least accurately forecast day.
    lundi = pire_jour - pd.DateOffset(days=pire_jour.weekday())
    semaine = (heures >= lundi) & (heures < lundi + pd.DateOffset(days=7))
    fig, ax = plt.subplots(figsize=(11, 4.8), layout="constrained")
    ax.plot(heures[semaine], reel[semaine], color="#165e72", label="Actual consumption")
    ax.plot(heures[semaine], prevu[semaine], color="#a94d24", linestyle="--",
            label="Forecast from previous week")
    jours = pd.date_range(lundi, periods=7, freq="D")
    ax.set_xticks(jours, jours.strftime("%d/%m"))
    ax.set(title=f"Swiss consumption · week of {lundi:%d/%m/%Y}",
           xlabel="Date (Swiss time)", ylabel="Consumption (MW)")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(DOSSIER / "baseline.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
