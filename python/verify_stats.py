"""Compute and compare batting KPIs for five IPL players.

Python and SQL output are compared against an external official-stats input CSV.
No official statistic is embedded in this repository; the official input must be
populated by the analyst from a cited authoritative source.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

PLAYERS = ["V Kohli", "RG Sharma", "DA Warner", "S Dhawan", "MS Dhoni"]


def python_stats(deliveries: pd.DataFrame, innings: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for player in PLAYERS:
        batting = deliveries[deliveries["batter"] == player]
        player_innings = innings[innings["batter"] == player]
        runs = int(batting["batter_runs"].sum())
        balls = int(batting["balls_faced"].sum())
        dismissals = int(player_innings["dismissed"].sum())
        rows.append({
            "player": player,
            "python_runs": runs,
            "python_balls": balls,
            "python_innings": len(player_innings),
            "python_not_out": int(player_innings["is_not_out"].sum()),
            "python_dismissals": dismissals,
            "python_average": round(runs / dismissals, 2) if dismissals else None,
            "python_strike_rate": round(runs * 100 / balls, 2) if balls else None,
        })
    return pd.DataFrame(rows)


def sql_stats(deliveries: pd.DataFrame, innings: pd.DataFrame) -> pd.DataFrame:
    connection = sqlite3.connect(":memory:")
    deliveries.to_sql("deliveries", connection, index=False, if_exists="replace")
    innings.to_sql("innings", connection, index=False, if_exists="replace")

    query = """
    WITH batting AS (
        SELECT batter AS player,
               SUM(batter_runs) AS sql_runs,
               SUM(balls_faced) AS sql_balls,
               SUM(CASE WHEN batter_runs=4 THEN 1 ELSE 0 END) AS sql_fours,
               SUM(CASE WHEN batter_runs=6 THEN 1 ELSE 0 END) AS sql_sixes
        FROM deliveries
        WHERE missing_ball_flag=0
        GROUP BY batter
    ), dismissals AS (
        SELECT batter AS player,
               COUNT(*) AS sql_innings,
               SUM(dismissed) AS sql_dismissals,
               SUM(is_not_out) AS sql_not_out
        FROM innings
        GROUP BY batter
    )
    SELECT b.player, b.sql_runs, b.sql_balls, b.sql_fours, b.sql_sixes,
           d.sql_innings, d.sql_dismissals, d.sql_not_out,
           CASE WHEN d.sql_dismissals>0
                THEN ROUND(b.sql_runs*1.0/d.sql_dismissals,2) END AS sql_average,
           CASE WHEN b.sql_balls>0
                THEN ROUND(b.sql_runs*100.0/b.sql_balls,2) END AS sql_strike_rate
    FROM batting b
    JOIN dismissals d USING(player)
    WHERE b.player IN (?, ?, ?, ?, ?)
    """
    result = pd.read_sql_query(query, connection, params=PLAYERS)
    connection.close()
    return result


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    clean_dir = root / "data" / "clean"
    docs_dir = root / "docs"

    deliveries = pd.read_csv(clean_dir / "deliveries_clean.csv")
    innings = pd.read_csv(clean_dir / "batting_innings_clean.csv")

    python_table = python_stats(deliveries, innings)
    sql_table = sql_stats(deliveries, innings)
    verification = python_table.merge(sql_table, on="player", how="outer")

    official_path = docs_dir / "official_player_stats.csv"
    if official_path.exists():
        official = pd.read_csv(official_path)
        verification = verification.merge(official, on="player", how="left")

    verification["python_sql_matches"] = (
        (verification["python_runs"] == verification["sql_runs"])
        & (verification["python_balls"] == verification["sql_balls"])
        & (verification["python_innings"] == verification["sql_innings"])
        & (verification["python_dismissals"] == verification["sql_dismissals"])
        & (verification["python_average"].round(2) == verification["sql_average"])
        & (verification["python_strike_rate"].round(2) == verification["sql_strike_rate"])
    )

    output_path = docs_dir / "verification_results.csv"
    verification.to_csv(output_path, index=False)

    print(verification.to_string(index=False))
    print(f"Wrote verification results to {output_path}")


if __name__ == "__main__":
    main()
