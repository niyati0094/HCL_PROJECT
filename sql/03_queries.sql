/* IPL KPI, ranking, edge-case, and validation queries.
   Assumes 01_ddl.sql and 02_load.sql have been run.
*/

/* Batting summary by player and season. */
WITH batting AS (
    SELECT s.season_name, p.player_name,
           SUM(f.batter_runs) AS total_runs,
           SUM(f.balls_faced) AS balls_faced,
           SUM(CASE WHEN f.batter_runs=4 THEN 1 ELSE 0 END) AS fours,
           SUM(CASE WHEN f.batter_runs=6 THEN 1 ELSE 0 END) AS sixes
    FROM fact_deliveries f
    JOIN dim_season s ON s.season_key=f.season_key
    JOIN dim_player p ON p.player_key=f.batter_key
    WHERE f.missing_ball_flag=0
    GROUP BY s.season_name, p.player_name
), dismissals AS (
    SELECT s.season_name, p.player_name, SUM(bi.dismissed) AS dismissals
    FROM fact_batting_innings bi
    JOIN dim_match m ON m.match_key=bi.match_key
    JOIN dim_season s ON s.season_key=m.season_key
    JOIN dim_player p ON p.player_key=bi.batter_key
    GROUP BY s.season_name, p.player_name
)
SELECT b.*, d.dismissals,
       CASE WHEN d.dismissals>0 THEN ROUND(b.total_runs/d.dismissals,2) END AS batting_average,
       CASE WHEN b.balls_faced>0 THEN ROUND(b.total_runs*100/b.balls_faced,2) END AS strike_rate
FROM batting b
LEFT JOIN dismissals d USING (season_name, player_name)
ORDER BY b.season_name, b.total_runs DESC;

/* Bowling summary by player and season. */
SELECT s.season_name, p.player_name,
       SUM(CASE
           WHEN f.is_wide=1 OR f.is_noball=1 THEN f.extra_runs + f.batter_runs
           ELSE f.batter_runs
       END) AS runs_conceded,
       SUM(CASE WHEN f.is_wicket=1 AND f.dismissal_kind IN
           ('caught','bowled','lbw','stumped','caught and bowled','hit wicket')
           THEN 1 ELSE 0 END) AS wickets,
       SUM(CASE WHEN f.missing_ball_flag=0 AND f.is_wide=0 AND f.is_noball=0 THEN 1 ELSE 0 END) AS legal_balls,
       SUM(CASE WHEN f.missing_ball_flag=0 THEN 1 ELSE 0 END) AS deliveries_bowled
FROM fact_deliveries f
JOIN dim_season s ON s.season_key=f.season_key
JOIN dim_player p ON p.player_key=f.bowler_key
GROUP BY s.season_name, p.player_name;

/* Season-wise top 10 batters: RANK keeps equal totals as equal rank. */
WITH totals AS (
    SELECT s.season_name, p.player_name, SUM(f.batter_runs) AS total_runs,
           RANK() OVER (PARTITION BY s.season_name ORDER BY SUM(f.batter_runs) DESC) AS season_rank
    FROM fact_deliveries f
    JOIN dim_season s ON s.season_key=f.season_key
    JOIN dim_player p ON p.player_key=f.batter_key
    WHERE f.missing_ball_flag=0
    GROUP BY s.season_name, p.player_name
)
SELECT * FROM totals WHERE season_rank<=10
ORDER BY season_name, season_rank, player_name;

/* Season-wise top 10 bowlers: RANK handles ties. */
WITH totals AS (
    SELECT s.season_name, p.player_name,
           SUM(CASE WHEN f.is_wicket=1 AND f.dismissal_kind IN
               ('caught','bowled','lbw','stumped','caught and bowled','hit wicket')
               THEN 1 ELSE 0 END) AS wickets,
           RANK() OVER (
               PARTITION BY s.season_name
               ORDER BY SUM(CASE WHEN f.is_wicket=1 AND f.dismissal_kind IN
                   ('caught','bowled','lbw','stumped','caught and bowled','hit wicket')
                   THEN 1 ELSE 0 END) DESC
           ) AS season_rank
    FROM fact_deliveries f
    JOIN dim_season s ON s.season_key=f.season_key
    JOIN dim_player p ON p.player_key=f.bowler_key
    GROUP BY s.season_name, p.player_name
)
SELECT * FROM totals WHERE season_rank<=10
ORDER BY season_name, season_rank, player_name;

/* Missing balls are excluded from run-rate denominators. */
SELECT COUNT(*) AS missing_ball_deliveries,
       SUM(CASE WHEN balls_faced=1 THEN 1 ELSE 0 END) AS valid_balls_faced
FROM fact_deliveries
WHERE missing_ball_flag=1;

/* Not-out and dismissal count for player scope. */
SELECT p.player_name,
       COUNT(*) AS batting_innings,
       SUM(bi.dismissed) AS dismissals,
       SUM(bi.is_not_out) AS not_out_innings
FROM fact_batting_innings bi
JOIN dim_player p ON p.player_key=bi.batter_key
WHERE p.player_name IN ('V Kohli','RG Sharma')
GROUP BY p.player_name;

/* Tie test example: equal totals receive identical RANK values. */
WITH x AS (
    SELECT p.player_name, SUM(f.batter_runs) AS runs,
           RANK() OVER (ORDER BY SUM(f.batter_runs) DESC) AS rank_value
    FROM fact_deliveries f
    JOIN dim_player p ON p.player_key=f.batter_key
    GROUP BY p.player_name
)
SELECT * FROM x WHERE rank_value<=5;
