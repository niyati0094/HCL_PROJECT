"""Clean raw IPL matches and deliveries CSV files for the analytics pipeline.

The files in data/raw are treated as immutable inputs.  This script writes
cleaned datasets and a data-quality report only under data/clean.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable

import pandas as pd


TEAM_ALIASES = {
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Royal Challengers Bengaluru": "Royal Challengers Bangalore",
}


def find_column(frame: pd.DataFrame, candidates: Iterable[str]) -> str:
    """Return the first matching column name; candidates may differ by dataset version."""
    lower_names = {column.lower(): column for column in frame.columns}
    for candidate in candidates:
        if candidate.lower() in lower_names:
            return lower_names[candidate.lower()]
    raise KeyError(f"Required column not found. Tried: {list(candidates)}")


def standardize_team(value: object) -> object:
    if pd.isna(value):
        return value
    text = str(value).strip()
    return TEAM_ALIASES.get(text, text)


def as_nullable_int(value: object) -> object:
    if pd.isna(value):
        return pd.NA
    try:
        number = float(value)
    except (TypeError, ValueError):
        return pd.NA
    return int(number) if number.is_integer() else pd.NA


def clean_matches(raw_path: Path) -> tuple[pd.DataFrame, dict]:
    frame = pd.read_csv(raw_path)
    original_count = len(frame)
    log: dict[str, object] = {"matches_original_rows": original_count}
    log["matches_null_counts_before_cleaning"] = {
        column: int(frame[column].isna().sum())
        for column in frame.columns
        if frame[column].isna().any()
    }

    required = ["id", "season", "date", "team1", "team2", "winner", "venue"]
    missing_columns = [name for name in required if name not in frame.columns]
    if missing_columns:
        raise KeyError(f"matches.csv is missing required columns: {missing_columns}")

    before = len(frame)
    frame = frame.drop_duplicates().copy()
    log["matches_duplicate_rows_removed"] = before - len(frame)

    team_replacements = 0
    for column in ("team1", "team2", "toss_winner", "winner"):
        if column in frame.columns:
            standardized = frame[column].map(standardize_team)
            team_replacements += int((frame[column].fillna("") != standardized.fillna("")).sum())
            frame[column] = standardized
    log["matches_team_name_values_standardized"] = team_replacements

    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    frame["date"] = frame["date"].dt.strftime("%Y-%m-%d")
    frame["season"] = frame["season"].astype("string").str.strip()

    text_columns = [
        column for column in frame.select_dtypes(include=["object"]).columns
        if column not in {"date", "season"}
    ]
    for column in text_columns:
        frame[column] = frame[column].replace({"": pd.NA, "NA": pd.NA, "N/A": pd.NA})

    log["matches_clean_rows"] = len(frame)
    log["matches_null_counts_after_cleaning"] = {
        column: int(frame[column].isna().sum())
        for column in frame.columns
        if frame[column].isna().any()
    }
    log["matches_invalid_dates"] = int(frame["date"].isna().sum())
    return frame, log


def clean_deliveries(raw_path: Path) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    frame = pd.read_csv(raw_path)
    original_count = len(frame)
    log: dict[str, object] = {"deliveries_original_rows": original_count}
    log["deliveries_null_counts_before_cleaning"] = {
        column: int(frame[column].isna().sum())
        for column in frame.columns
        if frame[column].isna().any()
    }

    match_id_column = find_column(frame, ["match_id", "match_id", "id"])
    inning_column = find_column(frame, ["inning", "innings"])
    batting_team_column = find_column(frame, ["batting_team"])
    bowling_team_column = find_column(frame, ["bowling_team"])
    batter_column = find_column(frame, ["batter", "batsman"])
    bowler_column = find_column(frame, ["bowler"])
    ball_column = find_column(frame, ["ball"])
    batsman_runs_column = find_column(frame, ["batsman_runs", "batter_runs"])
    extra_runs_column = find_column(frame, ["extra_runs"])
    total_runs_column = find_column(frame, ["total_runs"])

    extras_type_column = next(
        (column for column in frame.columns if column.lower() in {"extras_type", "extra_type"}),
        None,
    )
    wicket_column = next(
        (column for column in frame.columns if column.lower() in {"is_wicket"}),
        None,
    )
    dismissed_column = next(
        (column for column in frame.columns if column.lower() in {"player_dismissed"}),
        None,
    )
    dismissal_kind_column = next(
        (column for column in frame.columns if column.lower() in {"dismissal_kind"}),
        None,
    )

    before = len(frame)
    frame = frame.drop_duplicates().copy()
    log["deliveries_duplicate_rows_removed"] = before - len(frame)

    frame[batting_team_column] = frame[batting_team_column].map(standardize_team)
    frame[bowling_team_column] = frame[bowling_team_column].map(standardize_team)

    numeric_columns = [
        match_id_column, inning_column, ball_column,
        batsman_runs_column, extra_runs_column, total_runs_column,
    ]
    for column in numeric_columns:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")

    frame["valid_ball"] = (
        frame[ball_column].notna()
        & frame[ball_column].ge(1)
        & frame[match_id_column].notna()
        & frame[inning_column].notna()
        & frame[batter_column].notna()
        & frame[bowler_column].notna()
    )
    frame["missing_ball_flag"] = (~frame["valid_ball"]).astype("int8")
    log["deliveries_missing_or_invalid_ball_rows"] = int((~frame["valid_ball"]).sum())

    if extras_type_column:
        extras_type = frame[extras_type_column].fillna("").astype(str).str.strip().str.lower()
    else:
        extras_type = pd.Series("", index=frame.index)
    frame["is_wide"] = extras_type.eq("wides").astype("int8")
    frame["is_noball"] = extras_type.eq("noballs").astype("int8")

    frame["batter_runs"] = frame[batsman_runs_column].fillna(0).astype("int64")
    frame["extra_runs"] = frame[extra_runs_column].fillna(0).astype("int64")
    frame["total_runs"] = frame[total_runs_column].fillna(0).astype("int64")
    frame["balls_faced"] = (
        frame["valid_ball"] & frame["is_wide"].eq(0)
    ).astype("int8")

    if wicket_column:
        frame["is_wicket"] = pd.to_numeric(frame[wicket_column], errors="coerce").fillna(0).eq(1).astype("int8")
    else:
        frame["is_wicket"] = 0

    frame["player_dismissed"] = (
        frame[dismissed_column].replace({"NA": pd.NA, "": pd.NA}).str.strip()
        if dismissed_column else pd.NA
    )
    frame["dismissal_kind"] = (
        frame[dismissal_kind_column].replace({"NA": pd.NA, "": pd.NA}).str.strip()
        if dismissal_kind_column else pd.NA
    )

    innings = (
        frame[[match_id_column, inning_column, batter_column, "is_wicket"]]
        .rename(columns={
            match_id_column: "match_id",
            inning_column: "inning",
            batter_column: "batter",
        })
        .drop_duplicates(subset=["match_id", "inning", "batter"])
        .copy()
    )

    dismissed = set(
        frame.loc[frame["is_wicket"].eq(1), "player_dismissed"].dropna().tolist()
    )
    delivery_dismissals = (
        frame.loc[frame["is_wicket"].eq(1), [match_id_column, inning_column, "player_dismissed"]]
        .dropna()
        .rename(columns={
            match_id_column: "match_id",
            inning_column: "inning",
            "player_dismissed": "batter",
        })
        .drop_duplicates()
    )
    delivery_dismissals["dismissed"] = 1

    innings = innings.rename(columns={"is_wicket": "innings_row_wicket"})
    innings = innings.merge(
        delivery_dismissals,
        on=["match_id", "inning", "batter"],
        how="left",
    )
    innings["dismissed"] = innings["dismissed"].fillna(0).astype("int8")
    innings["is_not_out"] = (innings["dismissed"].eq(0)).astype("int8")

    log["deliveries_clean_rows"] = len(frame)
    log["deliveries_null_counts_after_cleaning"] = {
        column: int(frame[column].isna().sum())
        for column in frame.columns
        if frame[column].isna().any()
    }
    log["deliveries_wide_rows"] = int(frame["is_wide"].sum())
    log["deliveries_wicket_rows"] = int(frame["is_wicket"].sum())
    log["batting_innings_rows"] = len(innings)
    log["batting_innings_not_out_rows"] = int(innings["is_not_out"].sum())
    log["dismissed_player_names_not_in_delivery_batter_field"] = sorted(
        player for player in dismissed
        if player not in set(frame[batter_column].dropna().astype(str))
    )

    clean_name_map = {
        match_id_column: "match_id",
        inning_column: "inning",
        batting_team_column: "batting_team",
        bowling_team_column: "bowling_team",
        batter_column: "batter",
        bowler_column: "bowler",
        ball_column: "ball",
    }
    frame = frame.rename(columns=clean_name_map)

    return frame, innings, log


def write_quality_report(output_dir: Path, reports: list[dict]) -> None:
    combined: dict[str, object] = {"pipeline": "Kaggle IPL cleaning"}
    for report in reports:
        combined.update(report)
    report_path = output_dir / "data_quality_report.json"
    report_path.write_text(json.dumps(combined, indent=2), encoding="utf-8")

    rows = []
    for key, value in combined.items():
        rows.append({"metric": key, "value": json.dumps(value)})
    pd.DataFrame(rows).to_csv(output_dir / "data_quality_log.csv", index=False)


def parse_args() -> argparse.Namespace:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Clean Kaggle IPL raw CSV files")
    parser.add_argument("--raw-dir", type=Path, default=root / "data" / "raw")
    parser.add_argument("--output-dir", type=Path, default=root / "data" / "clean")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    matches, matches_log = clean_matches(args.raw_dir / "matches.csv")
    deliveries, innings, deliveries_log = clean_deliveries(args.raw_dir / "deliveries.csv")

    matches.to_csv(args.output_dir / "matches_clean.csv", index=False)
    deliveries.to_csv(args.output_dir / "deliveries_clean.csv", index=False)
    innings.to_csv(args.output_dir / "batting_innings_clean.csv", index=False)
    write_quality_report(args.output_dir, [matches_log, deliveries_log])

    print(f"Wrote {len(matches):,} clean match rows")
    print(f"Wrote {len(deliveries):,} clean delivery rows")
    print(f"Wrote {len(innings):,} batting-inning rows")
    print(f"Wrote data quality report to {args.output_dir}")


if __name__ == "__main__":
    main()
