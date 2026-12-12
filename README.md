# IPL / Cricket Player Performance Dashboard

This repository contains a reproducible IPL player-performance analytics project using the Kaggle IPL `matches.csv` and `deliveries.csv` datasets, Python/pandas, Oracle SQL, and Power BI.

The existing React/TypeScript application is not modified by the data pipeline.

## Project structure

```text
/data/raw                 Immutable Kaggle source CSVs
/data/clean               Clean CSVs and data-quality outputs
/python                   Cleaning and verification scripts
/sql                      Oracle DDL, load, query, and view scripts
/powerbi                  Power BI guide, DAX, and report placeholder
/docs                     Requirements, KPI, schema, verification, and insights
```

## Setup

### 1. Python environment

```powershell
python -m venv .venv
& .\.venv\Scripts\Activate.ps1
pip install -r python\requirements.txt
```

### 2. Clean the raw data

Place source files at:

- `data/raw/matches.csv`
- `data/raw/deliveries.csv`

Run:

```powershell
& .\.venv\Scripts\python.exe python\clean_ipl.py
& .\.venv\Scripts\python.exe python\generate_season_top.py
& .\.venv\Scripts\python.exe python\verify_stats.py
& .\.venv\Scripts\python.exe python\test_clean_ipl.py
```

### 3. Oracle

Run scripts in order:

1. `sql/01_ddl.sql`
2. Load clean CSV data into staging tables using `sql/05_load_staging_sqlldr_README.md`
3. `sql/02_load.sql`
4. `sql/04_views.sql`
5. Optional ad hoc validation: `sql/03_queries.sql`

## Clean outputs

- `data/clean/matches_clean.csv`
- `data/clean/deliveries_clean.csv`
- `data/clean/batting_innings_clean.csv`
- `data/clean/season_top_performers.csv`
- `data/clean/data_quality_report.json`
- `data/clean/data_quality_log.csv`

## Core KPI rules

- Batting average = runs / dismissals; not-out innings are excluded from dismissals.
- Strike rate = runs / valid balls faced × 100; wides and missing/invalid balls are excluded.
- Bowling economy = runs conceded × 6 / legal balls.
- Bowling average = runs conceded / bowler-credited wickets.
- Bowling strike rate = deliveries bowled / bowler-credited wickets.
- Season rankings use `RANK()` or `DENSE_RANK()` and preserve ties.

Full definitions are in `docs/kpi_definitions.md`.

## Verified five-player results

| Player | Runs | Dismissals | Average | Strike rate |
|---|---:|---:|---:|---:|
| V Kohli | 8014 | 207 | 38.71 | 132.05 |
| RG Sharma | 6630 | 222 | 29.86 | 131.11 |
| DA Warner | 6567 | 164 | 40.04 | 139.66 |
| S Dhawan | 6769 | 193 | 35.07 | 127.09 |
| MS Dhoni | 5243 | 134 | 39.13 | 137.54 |

Official-source fields remain pending in `docs/official_player_stats.csv` until each statistic is cited from an authoritative source.

## Power BI

Follow `powerbi/README.md`.

The report requires:

- Player Cards
- Season Top Performers
- Player Comparison
- Slicers for season, team, and player
- Season → player → match drill-down

## Screenshots

Add report screenshots to `powerbi/screenshots/`:

- `player-cards.png`
- `season-top-performers.png`
- `player-comparison.png`

## Key documentation

- `docs/problem_statement.md`
- `docs/kpi_definitions.md`
- `docs/data_quality_report.md`
- `docs/star_schema.md`
- `docs/er_diagram.mmd`
- `docs/verification_table.md`
- `docs/insights_summary.md`
