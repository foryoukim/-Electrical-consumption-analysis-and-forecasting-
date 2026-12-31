"""Daily comparison of electricity consumption forecasts in Switzerland."""

from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st


@st.cache_data
def charger_previsions():
    df = pd.read_csv(Path(__file__).with_name("previsions_2019.csv"))
    df.index = pd.to_datetime(df.pop("utc_timestamp"), utc=True).dt.tz_convert("Europe/Zurich")
    return df


st.set_page_config(page_title="Swiss electricity consumption")
st.title("Electricity consumption in Switzerland")
jour = st.date_input("Day in 2019 (Swiss time)", value=date(2019, 8, 1),
                     min_value=date(2019, 1, 1), max_value=date(2019, 12, 31),
                     format="DD/MM/YYYY")
if jour is None:
    st.stop()
serie = charger_previsions().loc[jour.isoformat()]
fig, ax = plt.subplots(figsize=(10, 4), layout="constrained")
for colonne, nom, couleur, style in [
    ("reel_mw", "Actual", "#183a4a", "-"),
    ("reference_mw", "Baseline (D − 7)", "#af591a", "--"),
    ("modele_mw", "Model", "#22766c", "-."),
]:
    ax.plot(range(len(serie)), serie[colonne], label=nom, color=couleur, linestyle=style)
positions = list(range(0, len(serie), 3))
heures = serie.index.strftime("%H h").tolist()
if len(serie) == 25:
    positions = sorted(set(positions) | {2, 3})
    heures[2:4] = ["02 h DST", "02 h standard"]
ax.set_xticks(positions, [heures[i] for i in positions])
ax.set(xlabel="Swiss time", ylabel="Consumption (MW)")
ax.legend(frameon=False, ncols=3)
ax.grid(axis="y", alpha=0.2)
st.pyplot(fig)
plt.close(fig)

st.subheader(f"Errors over the {len(serie)} hours of the day")
erreurs = serie[["reference_mw", "modele_mw"]].sub(serie["reel_mw"], axis=0).abs()
scores = pd.DataFrame({
    "Method": ["Baseline", "Model"],
    "MAE (MW)": erreurs.mean().to_numpy(),
    "MAPE (%)": 100 * erreurs.div(serie["reel_mw"], axis=0).mean().to_numpy(),
})
st.table(scores.set_index("Method").map(lambda x: f"{x:.2f}"))
