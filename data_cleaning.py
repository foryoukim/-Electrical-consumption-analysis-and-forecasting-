"""Check and export Swiss hourly consumption (OPSD 2020-10-06)."""

from pathlib import Path

import pandas as pd


DOSSIER = Path(__file__).resolve().parent
SOURCE = "time_series_60min_singleindex.csv"
URL = f"https://data.open-power-system-data.org/time_series/2020-10-06/{SOURCE}"
DATE = "utc_timestamp"
CHARGE = "CH_load_actual_entsoe_transparency"


def main():
    fichier = DOSSIER / SOURCE
    df = pd.read_csv(fichier if fichier.exists() else URL, usecols=[DATE, CHARGE])
    df[DATE] = pd.to_datetime(df[DATE], utc=True, errors="raise")
    if df[DATE].isna().any() or not df[DATE].is_monotonic_increasing:
        raise ValueError("Missing or unordered timestamps.")

    charge = df[CHARGE]
    vides = charge.isna()
    print("Missing cells (CSV row, header on row 1, then UTC date)")
    for i in df.index[vides]:
        print(i + 2, df.at[i, DATE])

    debut, fin = charge.first_valid_index(), charge.last_valid_index()
    if debut is None or vides.sum() != 3 or vides.loc[debut:fin].any():
        raise ValueError("The three expected missing cells are not all at the ends.")
    propre = df.loc[debut:fin]
    dates = propre[DATE]
    valeurs = propre[CHARGE]
    attendues = pd.date_range(dates.iloc[0], dates.iloc[-1], freq="h")
    print("Rows kept", len(propre))
    print("Duplicate rows", propre.duplicated().sum())
    print("Duplicate timestamps", dates.duplicated().sum())
    print("Missing hours", len(attendues.difference(dates)))
    print("Minimum (MW)", valeurs.min(), dates.loc[valeurs.idxmin()])
    print("Maximum (MW)", valeurs.max(), dates.loc[valeurs.idxmax()])
    print("Missing, zero, or negative values",
          valeurs.isna().sum(), valeurs.eq(0).sum(), valeurs.lt(0).sum())

    # Tukey rule: flag extremes for review and keep them.
    q1, q3 = valeurs.quantile([0.25, 0.75])
    marge = 1.5 * (q3 - q1)
    atypiques = ~valeurs.between(q1 - marge, q3 + marge)
    print("Tukey bounds (MW)", q1 - marge, q3 + marge)
    print("Out-of-bounds values", atypiques.sum())
    propre.to_csv(DOSSIER / "conso_ch.csv", index=False, date_format="%Y-%m-%dT%H:%M:%SZ")


if __name__ == "__main__":
    main()
