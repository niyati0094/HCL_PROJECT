"""Generate verified season top-batter and top-bowler tables from clean CSVs."""

from pathlib import Path

import pandas as pd


CREDITED_WICKET_KINDS = {
    "caught", "bowled", "lbw", "stumped",
    "caught and bowled", "hit wicket",
}


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    deliveries = pd.read_csv(root / "data" / "clean" / "deliveries_clean.csv")
    matches = pd.read_csv(root / "data" / "clean" / "matches_clean.csv")

    merged = deliveries.merge(
        matches[["id", "season"]],
        left_on="match_id",
        right_on="id",
        how="left",
        validate="many_to_one",
    )

    batters = (
        merged.groupby(["season", "batter"], as_index=False)
        .agg(total_runs=("batter_runs", "sum"))
    )
    batters["season_rank"] = batters.groupby("season")["total_runs"].rank(
        method="dense", ascending=False
    ).astype("int64")

    batters_top10 = batters[batters["season_rank"] <= 10].rename(
        columns={"batter": "player_name", "total_runs": "metric_value"}
    )
    batters_top10.insert(0, "performer_type", "BATTER")

    merged["bowler_wicket"] = (
        merged["is_wicket"].fillna(0).astype("int8")
        .where(merged["dismissal_kind"].isin(CREDITED_WICKET_KINDS), 0)
    )
    bowlers = (
        merged.groupby(["season", "bowler"], as_index=False)
        .agg(wickets=("bowler_wicket", "sum"))
    )
    bowlers["season_rank"] = bowlers.groupby("season")["wickets"].rank(
        method="dense", ascending=False
    ).astype("int64")

    bowlers_top10 = bowlers[bowlers["season_rank"] <= 10].rename(
        columns={"bowler": "player_name", "wickets": "metric_value"}
    )
    bowlers_top10.insert(0, "performer_type", "BOWLER")

    output = pd.concat([batters_top10, bowlers_top10], ignore_index=True)
    output = output[["season", "performer_type", "season_rank", "player_name", "metric_value"]]
    output = output.sort_values(
        ["season", "performer_type", "season_rank", "player_name"]
    )
    output.to_csv(root / "data" / "clean" / "season_top_performers.csv", index=False)

    print(output.to_string(index=False))


if __name__ == "__main__":
    main()
