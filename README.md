# Nordpool FI Spot Price Prediction

A hobby project that forecasts hourly electricity spot prices in Finland for about a week. It uses weather, power production, grid capacity, and calendar data. The forecasts are experimental and may miss price spikes.

- **Dashboard:** [Sähkövatkain](https://sahkovatkain.web.app/)
- **Raw forecast:** [prediction.json](deploy/prediction.json)
- **Home automation:** [Home Assistant setup](#home-assistant)

## Use the forecast data

[`prediction.json`](deploy/prediction.json) is an array of hourly `[timestamp_ms, price]` pairs. Timestamps are Unix milliseconds (UTC), and prices are in **euro cents per kWh, including VAT**. [`deploy/npf.py`](deploy/npf.py) shows how to fetch the forecast into a pandas DataFrame and save it as CSV. [`windpower.json`](deploy/windpower.json) uses the same timestamp format with wind power in MW.

### Home Assistant

- **Dashboard cards:** Install [ApexCharts Card](https://github.com/RomRider/apexcharts-card) and the [Nordpool integration](https://github.com/custom-components/nordpool) via [HACS](https://hacs.xyz). Add a Manual card using [`npf.yaml`](deploy/npf.yaml) or [`npf2.yaml`](deploy/npf2.yaml) to overlay published spot prices and the forecast. Replace the sample sensor entity ID with yours. The cards assume the sensor reports **EUR/kWh excluding VAT** and multiply by `125.5` to match the forecast units. Adjust the conversion if your sensor already includes VAT or reports cents. For the wind power chart, see [`npf_windpower.yaml`](deploy/npf_windpower.yaml).
- **Sensors for automations:** Install the separate [Nordpool Predict FI HACS integration](https://github.com/vividfog/nordpool-predict-fi-hacs), for example to schedule EV charging during cheaper hours. ApexCharts Card is not required for this option.

![Forecast shown in Home Assistant using ApexCharts](data/home_assistant_sample_plot.png)

## Run locally

From the repository root, with `uv` and the `sqlite3` CLI installed:

```sh
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
cp .env.local.template .env.local
```

Set `FINGRID_API_KEY` and `ENTSO_E_API_KEY` in `.env.local` (see [the template](.env.local.template)). Keep the template’s `LLM_*` values for forecasts without narration; if you use `--narrate`, configure an OpenAI-compatible endpoint, key, and model there.

### Restore the local database from the dump

Create a fresh database from the tracked SQL dump. Skip this step if you already have a local database you want to keep.

```sh
sqlite3 -bail data/prediction.db < data/dump.sql
```

The template’s `DB_PATH` points to `data/prediction.db`. To regenerate the tracked SQL dump, export only the `prediction` table: `sqlite3 -bail data/prediction.db '.dump prediction' > data/dump.sql`.

### Generate a forecast

```sh
# Train and print a forecast without committing to SQLite.
python nordpool_predict_fi.py --predict

# Commit the forecast and export the dashboard files locally.
python nordpool_predict_fi.py --predict --commit --deploy
```

`--predict` alone can still refresh `deploy/nuclear_outages.json`. Use `--deploy` with `--predict --commit` for a complete export. Add `--narrate` to that command to generate Finnish and English narration from the committed forecast. The export writes to `deploy/` by default; it does not publish to the live site.

### View your forecast in a browser (optional)

To see your generated forecast in the same dashboard used by the live site, start a local web server from the repository root. The dashboard reads `deploy/prediction.json` from your checkout. This does not publish anything, and you can skip it if you only need the JSON files.

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory deploy
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) on the same machine. Press **Ctrl+C** in the terminal when you’re done.

## How the forecast works

Each prediction run trains separate XGBoost models in memory for spot prices, daily volatility, and gaps in wind power data. The price model uses historical hourly observations and forecast inputs such as FMI wind and temperature, wind and nuclear generation, JAO import capacity, Baltic-area winds, solar irradiation, Syke hydrology, and calendar features. The FMI station lists are configurable in `.env.local`.

The dashboard’s UMAP feature map shows which training inputs behave similarly and how strongly each correlates with historical prices. Correlation is not a measure of how much the model relies on a feature.

## Adding a new data source

1. Add and backfill the column in the `prediction` table. See [`data/create/`](data/create/) for examples.
2. Add an update function that supplies recent and forecast values, then call it in the enrichment chain in [`nordpool_predict_fi.py`](nordpool_predict_fi.py). See [`util/fingrid_windpower_xgb.py`](util/fingrid_windpower_xgb.py) and [`util/openmeteo_solar.py`](util/openmeteo_solar.py) for examples.
3. If the price model should use the column, add it to the shared feature selection in [`util/features_pricing.py`](util/features_pricing.py).

## License

[MIT](LICENSE). The project and forecasts are provided as-is, with no guarantee of continued updates.
