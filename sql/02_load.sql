/* INSERT-based Oracle load workflow.

1. Run 01_ddl.sql.
2. Load cleaned CSV data into the *_STAGING tables below using SQL*Loader,
   Oracle external tables, or a secure import tool.
3. Run this file. It populates dimensions/facts with MERGE.
*/

CREATE TABLE dim_season_staging (season_name VARCHAR2(20));
CREATE TABLE dim_team_staging (team_name VARCHAR2(100));
CREATE TABLE dim_player_staging (player_name VARCHAR2(100));
CREATE TABLE dim_venue_staging (venue_name VARCHAR2(255), city VARCHAR2(100));

CREATE TABLE dim_match_staging (
    source_match_id NUMBER, season_name VARCHAR2(20), venue_name VARCHAR2(255),
    match_date DATE, match_type VARCHAR2(30), result VARCHAR2(30), result_margin NUMBER
);

CREATE TABLE fact_deliveries_staging (
    source_match_id NUMBER, season_name VARCHAR2(20), venue_name VARCHAR2(255),
    batting_team VARCHAR2(100), bowling_team VARCHAR2(100), batter VARCHAR2(100),
    bowler VARCHAR2(100), inning NUMBER, over_number NUMBER, ball_number NUMBER,
    batter_runs NUMBER, extra_runs NUMBER, total_runs NUMBER, balls_faced NUMBER,
    is_wide NUMBER, is_noball NUMBER, is_wicket NUMBER,
    player_dismissed VARCHAR2(100), dismissal_kind VARCHAR2(30), missing_ball_flag NUMBER
);

CREATE TABLE fact_batting_innings_staging (
    source_match_id NUMBER, inning NUMBER, batter VARCHAR2(100),
    dismissed NUMBER, is_not_out NUMBER
);

/* Populate dimensions. */
MERGE INTO dim_season d
USING (SELECT DISTINCT season_name FROM dim_season_staging WHERE season_name IS NOT NULL) s
ON (d.season_name = s.season_name)
WHEN NOT MATCHED THEN INSERT (season_key, season_name)
VALUES (DEFAULT, s.season_name);

MERGE INTO dim_team d
USING (SELECT DISTINCT team_name FROM dim_team_staging WHERE team_name IS NOT NULL) s
ON (d.team_name = s.team_name)
WHEN NOT MATCHED THEN INSERT (team_key, team_name)
VALUES (DEFAULT, s.team_name);

MERGE INTO dim_player d
USING (SELECT DISTINCT player_name FROM dim_player_staging WHERE player_name IS NOT NULL) s
ON (d.player_name = s.player_name)
WHEN NOT MATCHED THEN INSERT (player_key, player_name)
VALUES (DEFAULT, s.player_name);

MERGE INTO dim_venue d
USING (
    SELECT venue_name, MIN(city) AS city
    FROM dim_venue_staging
    WHERE venue_name IS NOT NULL
    GROUP BY venue_name
) s
ON (d.venue_name = s.venue_name)
WHEN NOT MATCHED THEN INSERT (venue_key, venue_name, city)
VALUES (DEFAULT, s.venue_name, s.city);

MERGE INTO dim_match d
USING (
    SELECT m.source_match_id, s.season_key, v.venue_key, m.match_date,
           m.match_type, m.result, m.result_margin
    FROM dim_match_staging m
    JOIN dim_season s ON s.season_name = m.season_name
    LEFT JOIN dim_venue v ON v.venue_name = m.venue_name
) q
ON (d.source_match_id = q.source_match_id)
WHEN NOT MATCHED THEN INSERT
(match_key, source_match_id, season_key, venue_key, match_date, match_type, result, result_margin)
VALUES (
    DEFAULT, q.source_match_id,
    q.season_key, q.venue_key, q.match_date, q.match_type, q.result, q.result_margin
);

/* Load the delivery fact. */
INSERT INTO fact_deliveries (
    match_key, season_key, venue_key, batting_team_key,
    bowling_team_key, batter_key, bowler_key, inning, over_number,
    ball_number, batter_runs, extra_runs, total_runs, balls_faced,
    is_wide, is_noball, is_wicket, player_dismissed, dismissal_kind, missing_ball_flag
)
SELECT
    dm.match_key, ds.season_key, dv.venue_key, bt.team_key, blt.team_key,
    ba.player_key, bo.player_key, st.inning, st.over_number, st.ball_number,
    NVL(st.batter_runs,0), NVL(st.extra_runs,0), NVL(st.total_runs,0),
    NVL(st.balls_faced,0), NVL(st.is_wide,0), NVL(st.is_noball,0),
    NVL(st.is_wicket,0), st.player_dismissed, st.dismissal_kind,
    NVL(st.missing_ball_flag,0)
FROM fact_deliveries_staging st
JOIN dim_match dm ON dm.source_match_id = st.source_match_id
JOIN dim_season ds ON ds.season_name = st.season_name
LEFT JOIN dim_venue dv ON dv.venue_name = st.venue_name
LEFT JOIN dim_team bt ON bt.team_name = st.batting_team
LEFT JOIN dim_team blt ON blt.team_name = st.bowling_team
LEFT JOIN dim_player ba ON ba.player_name = st.batter
LEFT JOIN dim_player bo ON bo.player_name = st.bowler;

/* Load batting innings for exact not-out/dismissal averages. */
MERGE INTO fact_batting_innings bi
USING (
    SELECT dm.match_key, st.inning, dp.player_key AS batter_key,
           MAX(NVL(st.dismissed,0)) AS dismissed,
           MAX(NVL(st.is_not_out,0)) AS is_not_out
    FROM fact_batting_innings_staging st
    JOIN dim_match dm ON dm.source_match_id = st.source_match_id
    JOIN dim_player dp ON dp.player_name = st.batter
    GROUP BY dm.match_key, st.inning, dp.player_key
) s
ON (bi.match_key=s.match_key AND bi.inning=s.inning AND bi.batter_key=s.batter_key)
WHEN MATCHED THEN UPDATE SET bi.dismissed=s.dismissed, bi.is_not_out=s.is_not_out
WHEN NOT MATCHED THEN INSERT (match_key, inning, batter_key, dismissed, is_not_out)
VALUES (s.match_key, s.inning, s.batter_key, s.dismissed, s.is_not_out);

COMMIT;
