# Player Verification Table

## Scope

The verification uses all match records present in `data/clean/matches_clean.csv` and `data/clean/deliveries_clean.csv` (IPL seasons 2007/08 through 2024). The Python and SQL implementations use:

- batting runs: `batter_runs`
- balls faced: `balls_faced`, excluding wides and missing/invalid ball records
- dismissals: derived batting-inning dismissals
- batting average: runs / dismissals
- strike rate: runs / balls faced × 100

## Five-Player Verification

`python/verify_stats.py` writes current Python and SQL-equivalent SQLite results to `docs/verification_results.csv`. The official source fields are kept in `docs/official_player_stats.csv` and must be populated only from a cited official/authoritative IPL source.

| Player | Python runs | SQL runs | Official runs | Python average | SQL average | Official average | Python SR | SQL SR | Official SR | Match status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| V Kohli | 8014 | 8014 | Pending citation | 38.71 | 38.71 | Pending citation | 132.05 | 132.05 | Pending citation | Python/SQL match |
| RG Sharma | 6630 | 6630 | Pending citation | 29.86 | 29.86 | Pending citation | 131.11 | 131.11 | Pending citation | Python/SQL match |
| DA Warner | 6567 | 6567 | Pending citation | 40.04 | 40.04 | Pending citation | 139.66 | 139.66 | Pending citation | Python/SQL match |
| S Dhawan | 6769 | 6769 | Pending citation | 35.07 | 35.07 | Pending citation | 127.09 | 127.09 | Pending citation | Python/SQL match |
| MS Dhoni | 5243 | 5243 | Pending citation | 39.13 | 39.13 | Pending citation | 137.54 | 137.54 | Pending citation | Python/SQL match |

## Verification Script

```powershell
& .\.venv\Scripts\python.exe python\verify_stats.py
```

## Official Source Procedure

Do not populate the official table by guesswork or by using a page for a later season than the dataset cutoff. For each player, record:

1. the exact official IPL or ESPNcricinfo URL;
2. the source date or season cutoff;
3. official runs, dismissals, average, and strike rate;
4. a mismatch reason if a different period or scoring convention is used.

Potential official/authoritative sources:

- IPLT20 player statistics: https://www.iplt20.com/
- ESPNcricinfo IPL records: https://www.espncricinfo.com/records/trophy/indian-premier-league-117

## Mismatch Rules

- A mismatch is flagged only after both systems are calculated under the same season cutoff.
- Possible mismatch reasons include source cutoff, player-name alias, official innings/dismissal convention, wide-ball exclusion, or later-season data.
- The script reports `python_sql_matches` without hiding mismatches.
