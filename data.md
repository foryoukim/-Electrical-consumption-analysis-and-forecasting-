# Electricity consumption in Switzerland

| Information | Answer |
| --- | --- |
| Download date | December 29, 2026 |
| Data version | 2020-10-06 |
| First date with a load value | January 1, 2015 at 01:00 UTC |
| Last date with a load value | September 30, 2020 at 22:00 UTC |
| Load unit | Megawatt (MW) |
| Number of missing cells in the column | 3 out of 50,401 hourly rows |

The dates correspond to the `utc_timestamp` values for which `CH_load_actual_entsoe_transparency` is populated. [Analyzed CSV file](https://data.open-power-system-data.org/time_series/2020-10-06/time_series_60min_singleindex.csv) · [Open Power System Data documentation](https://data.open-power-system-data.org/time_series/2020-10-06/)

## Checks after cleaning

| Check | Result |
| --- | --- |
| Position of the 3 missing cells | Two at the beginning (31/12/2014 at 23:00 and 01/01/2015 at 00:00 UTC) and one at the end (30/09/2020 at 23:00 UTC). Rows 2, 3, and 50,402 of the CSV, counting the header as row 1. |
| Number of rows after cleaning | 50,398 |
| Duplicates | 0 duplicate rows and 0 repeated timestamps |
| Missing hours between start and end | 0 |
| Minimum load (MW) and date | 1,483.48 MW on 30/08/2015 at 03:00 UTC |
| Maximum load (MW) and date | 18,544.38 MW on 09/07/2015 at 10:00 UTC |

## Analysis in Swiss time

The 50,398 hourly measurements were converted to Swiss time (`Europe/Zurich`) before forming the groups. Each average uses the observed hours, including during daylight saving time changes. The two partial days at the ends appear in the daily chart.

| Question | Answer |
| --- | --- |
| Hour with the highest load | 12:00, with 7,420 MW on average |
| Hour with the lowest load | 01:00, with 6,084 MW on average |
| Difference between weekday and weekend (%) | +11.25% from Monday to Friday (6,914 MW), compared with Saturday and Sunday (6,215 MW). Computed on unrounded averages: (weekday − weekend) / weekend × 100. |
| Highest and lowest months | January comes first (7,701 MW on average) and August last (5,994 MW). |
| A surprising observation | The peak of the average profile shifts by two hours on weekends: from 12:00 on weekdays to 14:00 on Saturday and Sunday. |

## Weekly baseline forecast

For each hour of 2019 (Swiss time), the forecast takes the measurement observed exactly 168 hours earlier. The December 2018 measurements are therefore used for the first January forecasts. Evaluation excludes 2020.

| Metric | Result |
| --- | --- |
| Number of evaluated hours | 8,760 |
| MAE (MW) | 401.95 MW |
| MAPE (%) | 6.36% |
| Day with the largest error | Thursday, August 1, 2019, with a daily MAE of 1,524.71 MW |
| Possible explanation | Swiss National Day may have reduced demand. Average consumption on August 1 was 4,478 MW, compared with 6,002 MW on Thursday, July 25, used for the forecast. |
