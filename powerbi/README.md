# Power BI Dashboard Build Guide

## Data sources

Preferred source: Oracle views:

- `VW_BATTING_SUMMARY`
- `VW_BOWLING_SUMMARY`
- `VW_SEASON_TOP_PERFORMERS`
- `VW_PLAYER_COMPARE`

Fallback source: `data/clean/matches_clean.csv`, `deliveries_clean.csv`, and `batting_innings_clean.csv`.

## Build steps

1. Open Power BI Desktop and create `IPL Player Performance Dashboard.pbix` in this folder.
2. Import the Oracle views or clean CSV files.
3. Set data types for dates, seasons, runs, balls, and numeric flags.
4. Create relationships from player and season dimensions to summary views.
5. Add the measures from `dax_measures.dax`.
6. Create the three required report pages.
7. Save and add screenshots to `powerbi/screenshots/`.

## Page 1 — Player Cards

Show selected player KPIs:

- Total runs
- Balls faced
- Batting average
- Strike rate
- Fours
- Sixes
- Wickets
- Bowling economy
- Bowling average
- Bowling strike rate

Add a season trend chart and slicers for season, team, and player.

## Page 2 — Season Top Performers

Use `VW_SEASON_TOP_PERFORMERS` or aggregate the clean delivery data.

Create separate batter and bowler bar charts. Display season rank and metric value. Do not remove tied players; 2019 has an equal first-place wicket tie between Imran Tahir and Kagiso Rabada in this dataset.

## Page 3 — Player Comparison

Add two independent player selectors and show both players side by side. Include batting and bowling KPIs and a clustered comparison chart. Ensure both selectors use the same season/team filter context.

## DAX

Use `dax_measures.dax` for total runs, balls, dismissal-based batting average, strike rate, bowling economy, bowling average, bowling strike rate, and tie-preserving ranks.

## Drill-down and formatting

- Slicers: season, team, player.
- Drill hierarchy: season → player → match.
- Format averages and rates to 2 decimals.
- Format totals as whole numbers.
- Display `N/A` for no-dismissal batting averages and no-ball or no-wicket rates.

## Verification checklist

- V Kohli: 8014 runs, 6069 balls, 38.71 average, 132.05 strike rate.
- RG Sharma: 6630 runs, 5057 balls, 29.86 average, 131.11 strike rate.
- DA Warner: 6567 runs, 4702 balls, 40.04 average, 139.66 strike rate.
- S Dhawan: 6769 runs, 5326 balls, 35.07 average, 127.09 strike rate.
- MS Dhoni: 5243 runs, 3812 balls, 39.13 average, 137.54 strike rate.
