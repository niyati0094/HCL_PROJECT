/* Power BI views over the Oracle star schema. */

CREATE OR REPLACE VIEW vw_batting_summary AS
WITH batting AS (
    SELECT s.season_name, p.player_key, p.player_name,
           SUM(f.batter_runs) AS total_runs,
           SUM(f.balls_faced) AS balls_faced,
           SUM(CASE WHEN f.batter_runs=4 THEN 1 ELSE 0 END) AS fours,
           SUM(CASE WHEN f.batter_runs=6 THEN 1 ELSE 0 END) AS sixes
    FROM fact_deliveries f
    JOIN dim_season s ON s.season_key=f.season_key
    JOIN dim_player p ON p.player_key=f.batter_key
    WHERE f.missing_ball_flag=0
    GROUP BY s.season_name, p.player_key, p.player_name
), dismissals AS (
    SELECT s.season_name, bi.batter_key,
           SUM(bi.dismissed) AS dismissals,
           SUM(bi.is_not_out) AS not_out_innings
    FROM fact_batting_innings bi
    JOIN dim_match m ON m.match_key=bi.match_key
    JOIN dim_season s ON s.season_key=m.season_key
    GROUP BY s.season_name, bi.batter_key
)
SELECT b.season_name, b.player_key, b.player_name,
       b.total_runs, b.balls_faced, b.fours, b.sixes,
       NVL(d.dismissals,0) AS dismissals,
       NVL(d.not_out_innings,0) AS not_out_innings,
       CASE WHEN NVL(d.dismissals,0)>0
            THEN ROUND(b.total_runs/d.dismissals,2) END AS batting_average,
       CASE WHEN b.balls_faced>0
            THEN ROUND(b.total_runs*100/b.balls_faced,2) END AS strike_rate
FROM batting b
LEFT JOIN dismissals d
ON d.season_name=b.season_name AND d.batter_key=b.player_key;

CREATE OR REPLACE VIEW vw_bowling_summary AS
WITH bowling AS (
    SELECT s.season_name, p.player_key, p.player_name,
           SUM(CASE WHEN f.is_wicket=1 AND f.dismissal_kind IN
               ('caught','bowled','lbw','stumped','caught and bowled','hit wicket')
               THEN 1 ELSE 0 END) AS wickets,
           SUM(CASE WHEN f.missing_ball_flag=0 AND f.is_wide=0 AND f.is_noball=0
               THEN 1 ELSE 0 END) AS legal_balls,
           SUM(CASE WHEN f.missing_ball_flag=0 THEN 1 ELSE 0 END) AS deliveries_bowled,
           SUM(CASE
               WHEN f.is_wide=1 OR f.is_noball=1 THEN f.extra_runs + f.batter_runs
               ELSE f.batter_runs
           END) AS runs_conceded
    FROM fact_deliveries f
    JOIN dim_season s ON s.season_key=f.season_key
    JOIN dim_player p ON p.player_key=f.bowler_key
    GROUP BY s.season_name, p.player_key, p.player_name
)
SELECT season_name, player_key, player_name, wickets,
       legal_balls, deliveries_bowled, runs_conceded,
       CASE WHEN legal_balls>0
            THEN ROUND(runs_conceded*6/legal_balls,2) END AS bowling_economy,
       CASE WHEN wickets>0
            THEN ROUND(runs_conceded/wickets,2) END AS bowling_average,
       CASE WHEN wickets>0
            THEN ROUND(deliveries_bowled/wickets,2) END AS bowling_strike_rate
FROM bowling;

CREATE OR REPLACE VIEW vw_season_top_performers AS
WITH bat AS (
    SELECT season_name, player_name, total_runs,
           RANK() OVER (PARTITION BY season_name ORDER BY total_runs DESC) AS season_rank
    FROM vw_batting_summary
), bowl AS (
    SELECT season_name, player_name, wickets,
           RANK() OVER (PARTITION BY season_name ORDER BY wickets DESC) AS season_rank
    FROM vw_bowling_summary
)
SELECT 'BATTER' AS performer_type, season_name, player_name,
       total_runs AS metric_value, season_rank
FROM bat
WHERE season_rank<=10
UNION ALL
SELECT 'BOWLER' AS performer_type, season_name, player_name,
       wickets AS metric_value, season_rank
FROM bowl
WHERE season_rank<=10;

CREATE OR REPLACE VIEW vw_player_compare AS
SELECT b.season_name, b.player_name,
       b.total_runs, b.balls_faced, b.fours, b.sixes,
       b.dismissals, b.not_out_innings, b.batting_average, b.strike_rate,
       wb.wickets, wb.runs_conceded, wb.bowling_economy,
       wb.bowling_average, wb.bowling_strike_rate
FROM vw_batting_summary b
FULL OUTER JOIN vw_bowling_summary wb
ON wb.season_name=b.season_name AND wb.player_name=b.player_name;
