# IPL Player Performance — Key Insights

The following insights are calculated directly from `deliveries_clean.csv`, `matches_clean.csv`, and `batting_innings_clean.csv`. They describe the dataset period through the 2024 season.

## 1. Virat Kohli is the highest-run five-player verification leader

Across the full clean delivery dataset, V Kohli scored 8,014 runs, ahead of the other four verification players: S Dhawan (6,769), RG Sharma (6,630), DA Warner (6,567), and MS Dhoni (5,243). These totals use `batter_runs` and include the full dataset period.

## 2. David Warner has the highest strike rate among the five verified players

For the five-player verification set, DA Warner's calculated strike rate is 139.66, above MS Dhoni (137.54), V Kohli (132.05), RG Sharma (131.11), and S Dhawan (127.09). His 6,567 runs came from 4,702 valid non-wide balls.

## 3. MS Dhoni has the largest not-out proportion among the five players

MS Dhoni has 94 not-out innings among 228 batting-inning records, excluding 134 dismissals. This is materially higher than V Kohli (39 not outs), RG Sharma (30), S Dhawan (29), and DA Warner (23).

## 4. 2016 was Virat Kohli's orange-cap season

V Kohli scored 973 runs in the 2016 season, the highest season run total in the 17-season listing. That result is based on the cleaned season merged with match records.

## 5. The season ranking table covers 17 season labels

The generated season table contains 17 season labels from `2007/08` through `2024`. Each season has separate BATTER and BOWLER ranking rows, preserving ties with the dense-rank method.

## 6. Bowler ranking ties are preserved

The 2019 season has an equal rank for Imran Tahir and Kagiso Rabada with 26 bowler-credited wickets. This demonstrates why `RANK()` or `DENSE_RANK()` must not be replaced by a plain top-row filter.

## 7. Wide balls affect batting and bowling denominators differently

The cleaned dataset contains 8,380 wide deliveries. Wides are excluded from `balls_faced` but remain deliveries bowled and contribute extra runs in the bowler runs-conceded field.

## 8. Missing-ball handling is explicit

The cleaning report records 0 missing/invalid ball rows in this dataset, and the pipeline retains a flag for future reruns. Any row with `missing_ball_flag = 1` is excluded from balls-faced and legal-ball arithmetic.
