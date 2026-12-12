# Project 21 — IPL / Cricket Player Performance Dashboard

## 1. Problem Statement

Cricket statistics are commonly reported in mixed formats across sources, and raw ball-by-ball data does not directly provide decision-ready measures such as batting average, strike rate, bowling economy, or season rankings. This project builds a reproducible analytics pipeline from the Kaggle IPL `matches.csv` and `deliveries.csv` datasets and presents verified player and team performance insights.

The system must convert raw match and delivery records into clean, validated data; load it into an Oracle star schema; calculate standard player KPIs; and expose the results to Power BI for interactive reporting.

## 2. Objectives

1. Standardize and clean IPL match and delivery data without altering the raw files.
2. Produce a documented batting and bowling model with correct not-out and ranking rules.
3. Compute season-wise top batters and bowlers using `RANK()` or `DENSE_RANK()`.
4. Compare two selected players side by side in a Power BI page.
5. Cross-check representative player statistics against official statistics.
6. Provide a rerunnable pipeline, tests for edge cases, and documented data-quality decisions.

## 3. Dataset Scope

- **Raw source:** Kaggle IPL dataset files
- **Match data:** `data/raw/matches.csv`
- **Delivery data:** `data/raw/deliveries.csv`
- **Clean outputs:** generated under `data/clean/`
- **Raw data rule:** files in `data/raw/` must remain unchanged.

The repository must not claim that a computed number is official unless it is compared with a cited official or authoritative source.

## 4. Analytical Requirements

### Batting

- Total runs
- Balls faced
- Batting average
- Batting strike rate
- Fours and sixes
- Player rankings by season

### Bowling

- Wickets
- Runs conceded
- Overs bowled
- Bowling economy
- Bowling average
- Bowling strike rate
- Bowler rankings by season

### Reporting

- Season top run-scorers
- Season top wicket-takers
- Player cards for key KPIs
- Side-by-side player comparison
- Filters for season, team, and player
- Drill-down from season to player or match information

## 5. Data and Business Rules

- Runs are aggregated only from delivery records attributable to the batter or bowler as defined in the KPI document.
- Wide balls are not included in balls faced for batting strike rate.
- Missing ball numbers or invalid delivery values must be logged and excluded from rate calculations rather than silently corrected.
- A batter's innings is not out when no dismissal credit is recorded for that batter in that innings.
- Tied rankings must preserve equal ranks; documentation must state whether the report uses `RANK()` or `DENSE_RANK()`.
- A player with no valid balls may have an undefined or zero strike rate according to the documented presentation rule, not an infinite value.

## 6. Verification and Acceptance

The pipeline must:

1. Produce reproducible Python and Oracle results for five selected players.
2. Compare them with official statistics in a verification table.
3. Explain every mismatch as a data-period, season-coverage, dismissal-rule, extra-ball, or source-definition difference.
4. Demonstrate not-out innings handling, tied-rank behavior, and missing-balls handling through tests or validation queries.

## 7. Deliverables

- Cleaned CSV datasets and data-quality log
- Oracle star schema DDL and load scripts
- Oracle KPI, ranking, and Power BI view queries
- Mermaid ER diagram and exportable image
- Python or SQL verification evidence
- Power BI build guide and dashboard pages
- Reproducible setup instructions

## 8. Success Criteria

The project is successful when a reviewer can run the documented pipeline, reproduce the KPI outputs, verify at least five player examples, understand the ranking and edge-case rules, and explain the dashboard findings without relying on undocumented calculations.
