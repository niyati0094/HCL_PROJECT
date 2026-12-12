# IPL Star Schema

## Grain

`FACT_DELIVERIES` has one row per delivery from `deliveries_clean.csv`. Each delivery is connected to a match, season, venue, batting team, bowling team, batter, and bowler. This table is the source of truth for batting totals, balls faced, wickets, runs conceded, and four/six counts.

## Dimensions

### DIM_PLAYER

- Surrogate key: `player_key`
- Natural key: player name
- Includes batters, bowlers, and non-strikers represented in the delivery data

### DIM_TEAM

- Surrogate key: `team_key`
- Natural key: standardized team name
- Used for batting team and bowling team roles

### DIM_SEASON

- Surrogate key: `season_key`
- Natural key: season label, such as `2007/08`

### DIM_MATCH

- Surrogate key: `match_key`
- Natural key: source `match_id`
- References season and venue dimensions

### DIM_VENUE

- Surrogate key: `venue_key`
- Natural key: standardized venue name
- Stores city where available

## Fact Table

`FACT_DELIVERIES` stores foreign keys to the dimensions plus additive delivery measures:

- `batter_runs`
- `extra_runs`
- `total_runs`
- `balls_faced`
- `is_wide`
- `is_noball`
- `is_wicket`
- `missing_ball_flag`

The fact table should use `balls_faced = 0` for wides and missing/invalid ball records. The fact should retain the delivery record even when an optional dismissal or extras field is null.

## Design Notes

- Dimensional keys are surrogate keys; source match IDs remain in `DIM_MATCH` for traceability.
- The season key is stored directly in the fact to simplify season ranking queries, while it remains consistent with `DIM_MATCH.season_key`.
- The venue key is stored directly in the fact for convenient reporting.
- `DIM_TEAM` is role-independent: batting-team and bowling-team keys point to the same dimension table.
- `DIM_PLAYER` is role-independent: batter and bowler keys point to the same dimension table.

## Relationship Cardinality

- One season has many matches.
- One venue hosts many matches.
- One match has many deliveries.
- One player can appear as batter or bowler on many deliveries.
- One team can participate in many matches and many deliveries.
