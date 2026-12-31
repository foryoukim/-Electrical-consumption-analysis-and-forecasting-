"""Swiss-time analysis of hourly consumption published by OPSD."""

from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


DOSSIER = Path(__file__).resolve().parent
MOIS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def graphique(titre, abscisse):
    fig, ax = plt.subplots(figsize=(10, 4.5), layout="constrained")
    ax.set_title(titre, loc="left", fontsize=16, fontweight="bold", pad=14)
    ax.set(xlabel=abscisse, ylabel="Average consumption (MW)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:,.0f}".replace(",", " ")))
    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    return fig, ax


def enregistrer(fig, nom):
    fig.savefig(DOSSIER / f"{nom}.png", dpi=160)
    plt.close(fig)


def main():
    df = pd.read_csv(DOSSIER / "conso_ch.csv")
    df.index = pd.to_datetime(df["utc_timestamp"], utc=True).dt.tz_convert("Europe/Zurich")
    charge = df["CH_load_actual_entsoe_transparency"]
    jour = charge.resample("D").mean()
    heure = charge.groupby(charge.index.hour).mean()
    mois = charge.groupby(charge.index.month).mean()
    semaine = charge.index.day_of_week < 5

    fig, ax = graphique("Daily consumption in Switzerland", "Date in Switzerland")
    ax.plot(jour.index.tz_localize(None), jour, color="#165e72", linewidth=0.85)
    enregistrer(fig, "moyenne_journaliere")

    fig, ax = graphique("Average hourly profile in Switzerland", "Swiss time")
    ax.plot(heure.index, heure, color="#165e72", marker="o")
    ax.set_xticks(range(24))
    enregistrer(fig, "profil_horaire")

    fig, ax = graphique("Weekdays and weekends in Switzerland", "Swiss time")
    for masque, nom, couleur in [(semaine, "Monday to Friday", "#165e72"),
                                 (~semaine, "Saturday and Sunday", "#a94d24")]:
        serie = charge[masque]
        profil = serie.groupby(serie.index.hour).mean()
        ax.plot(profil.index, profil, marker="o", color=couleur, label=nom)
        print(nom, "mean (MW)", serie.mean(), "hourly peak", profil.idxmax())
    ax.set_xticks(range(24))
    ax.legend(frameon=False)
    enregistrer(fig, "semaine_weekend")

    fig, ax = graphique("Average consumption by month of the year", "Month in Switzerland")
    ax.bar(mois.index, mois, color="#165e72")
    ax.set_xticks(mois.index, MOIS)
    enregistrer(fig, "profil_mensuel")

    print("Extreme hours (max, min)", heure.idxmax(), heure.idxmin())
    print("Extreme months (max, min)", mois.idxmax(), mois.idxmin())
    print("Weekday excess (%)", 100 * (charge[semaine].mean() / charge[~semaine].mean() - 1))
    print("Peak load (Swiss time)", charge.idxmax())


if __name__ == "__main__":
    main()
