# IPL Cleaning Data Quality Report

## Raw-to-Clean Summary

| Dataset | Original rows | Duplicate rows removed | Clean rows | Missing/invalid rows |
|---|---:|---:|---:|---:|
| matches.csv | 1,095 | 0 | 1,095 | 0 invalid dates |
| deliveries.csv | 260,920 | 0 | 260,920 | 0 missing/invalid ball rows |

## Cleaning Actions

- Copied source files unchanged into `data/raw/`.
- Removed exact duplicate rows from both datasets; no exact duplicates were found.
- Parsed match dates with invalid dates logged as `NA` rather than invented.
- Standardized legacy team names during cleaning:
  - `Delhi Daredevils` → `Delhi Capitals`
  - `Kings XI Punjab` → `Punjab Kings`
  - `Royal Challengers Bengaluru` → `Royal Challengers Bangalore`
- Added `valid_ball` and `missing_ball_flag` to delivery records.
- A delivery ball is valid when ball number is numeric and at least 1, and match, inning, batter, and bowler fields are populated.
- Missing or invalid ball rows are retained with `missing_ball_flag = 1`, but excluded from balls-faced and balls-bowled denominator calculations.
- Added `is_wide`, `is_noball`, `batter_runs`, `extra_runs`, `total_runs`, and `balls_faced` fields.
- Wide deliveries are excluded from `balls_faced`.
- Derived batting innings and `is_not_out` from player appearances and `player_dismissed` records.

## Current Dataset Counts

| Metric | Count |
|---|---:|
| Match rows | 1,095 |
| Delivery rows | 260,920 |
| Wide delivery rows | 8,380 |
| Wicket rows | 12,950 |
| Derived batting-inning rows | 16,581 |
| Derived not-out innings | 3,684 |

## Known Nulls and Validation Notes

The cleaned match file retains source nulls in optional fields such as city, player of match, result margin, target values, and method. The cleaning process does not convert these optional nulls to zero.

The cleaned delivery file retains null values in extras type, player dismissed, dismissal kind, and fielder. These nulls are expected: most deliveries are not extras or wickets and therefore do not have these fields.

One dismissal name, `A Nel`, does not occur in the delivery batter field. This was logged for later validation and is not silently renamed or assigned to another player.

## Reproducibility

Run:

```powershell
& .\.venv\Scripts\python.exe python\clean_ipl.py
```

Machine-readable outputs:

- `data/clean/data_quality_report.json`
- `data/clean/data_quality_log.csv`
