# Bike Share ETL Pipeline

DS 2022 Data Project 1. This pipeline takes daily bike share rental data from Washington D.C. (2011-2012) and turns it into monthly rental totals. It runs in a Docker container and saves the result as a CSV on the host machine, and can also load it into MongoDB Atlas.

**Data:** UCI Bike Sharing Dataset (`data/day.csv`, 731 daily rows). Fanaee-T, H. (2013), https://doi.org/10.24432/C5W894, CC BY 4.0.

## Architecture

![architecture diagram](assets/architecture.png)

- **extract()**: reads the CSV and checks required columns
- **transform()**: fixes types, drops duplicate days, rejects rows with missing or negative counts, adds `year_month`, sums by the month
- **load()**: writes `output/monthly_rentals.csv`
- **load_to_mongo()**: loads the same rows into MongoDB if your `MONGO_URI` is set

## Commands
```bash
docker build -t bike-etl .
docker run --rm -v "$(pwd)/data:/app/data" -v "$(pwd)/output:/app/output" bike-etl
docker run --rm bike-etl pytest -v
```
No configuration is needed for the basic run. The only config is `MONGO_URI` in `.env` for the optional mongodb load (see .env.example).

## Output

`output/monthly_rentals.csv`: 24 rows with `year_month, casual, registered, total_rentals`. `output/` is mounted from the host so the file stays after the container exits. An example is in expected_output/.




## Extra credit

- **Metrics:** each run prints records read, rejected, written, and elapsed time.
- **MongoDB:** copy `.env.example` to .env, add your Atlas URI, then run `docker run --rm --env-file .env -v "$(pwd)/data:/app/data" -v "$(pwd)/output:/app/output" bike-etl`. Proof: `assets/mongo_atlas.png`.
- **GHCR:** `docker run --rm -v "$(pwd)/output:/app/output" ghcr.io/zandernhoo/bike-etl:v1.0.0`

## Credits

Data from UCI (above). Uses pandas, pymongo, pytest, and the uv Docker image from Astral. Docker setup based on the DS 2022 Lab 09 example.