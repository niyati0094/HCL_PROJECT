# Loading Clean CSVs into Oracle

## Option 1 — SQL*Loader (recommended)

Create Oracle staging tables using the definitions in `02_load.sql`, then use SQL*Loader for each clean CSV.

Example control file pattern:

```text
LOAD DATA
INFILE '/absolute/path/to/matches_clean.csv'
INTO TABLE dim_match_staging
APPEND
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(source_match_id FILLER, season_name, city FILLER, match_date DATE "YYYY-MM-DD", ...)
```

Map only the staging-table columns in the physical control file. Oracle SQL*Loader column order must match the CSV and staging definitions.

## Option 2 — Oracle external tables or INSERT import

A DBA or Oracle client can load the clean CSVs into the staging tables through external tables, SQL Developer Import Data, or a controlled ETL tool. After staging is populated, run `02_load.sql` and commit.

## Dimension staging rows

Before running the fact loads:

- `dim_season_staging`: distinct seasons
- `dim_team_staging`: union of team1, team2, toss winner, and delivery batting/bowling teams
- `dim_player_staging`: union of batter, bowler, and non-striker names
- `dim_venue_staging`: distinct venue and city pairs
- `dim_match_staging`: source match ID and match attributes
- `fact_deliveries_staging`: one row per delivery
- `fact_batting_innings_staging`: one row per derived batting innings

Run in order:

1. `sqlplus user/password@service @sql/01_ddl.sql`
2. Load staging tables
3. `sqlplus user/password@service @sql/02_load.sql`
4. `sqlplus user/password@service @sql/04_views.sql`
