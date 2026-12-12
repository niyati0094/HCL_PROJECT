# KPI Definitions

## Scope and Grain

The batting grain is **player + innings** for counting innings, not-outs, and dismissals. Batting totals for a player-season or player-career report are sums of delivery-level runs and valid balls faced. The bowling grain is **player + match innings** or delivery aggregation for runs and wickets. All formulas below operate over the included dataset period and filters.

## Batting KPIs

### 1. Total Runs

**SQL/Python definition:** Runs scored by the batter on deliveries in the selected scope.

$$\text{Total Runs} = \sum \text{batter_runs}$$

Wide runs are attributed to the bowler or extras field depending on the source's stat convention and are not batter runs. The `batter_runs` column should be used for batting total runs unless the dataset schema or verification source defines a different convention.

### 2. Balls Faced

**Definition:** The number of valid deliveries where the player was on strike and the delivery was not a wide.

$$\text{Balls Faced} = \text{count(valid non-wide deliveries faced by batter)}$$

No-balls are included in balls faced for this project because the batter may face and score from a no-ball. Invalid or missing ball numbers are counted as missing and excluded from rate-denominator logic until repaired or explicitly documented.

### 3. Batting Average

**Definition:** Runs scored per dismissal. Not-out innings are excluded from the dismissals denominator.

$$\text{Batting Average} = \frac{\text{Total Runs}}{\text{Number of Dismissals}}$$

A dismissal occurs when the batter is the named dismissed player in the delivery record. An innings with no dismissal for that batter is counted as not out. If dismissals are zero, the batting average is reported as `NULL` to avoid dividing by zero. For display, Power BI may show `N/A`, while underlying result remains `NULL`.

### 4. Batting Strike Rate

**Definition:** Runs scored per 100 valid balls faced.

$$\text{Batting Strike Rate} = \frac{\text{Total Runs}}{\text{Balls Faced}} \times 100$$

Wides are excluded from balls faced. If balls faced is zero, strike rate is `NULL`, not infinity.

### 5. Fours

**Definition:** Count of deliveries on which the batter scored exactly four runs.

$$\text{Fours} = \sum 1 \;\text{where batter_runs = 4}$$

### 6. Sixes

**Definition:** Count of deliveries on which the batter scored exactly six runs.

$$\text{Sixes} = \sum 1 \;\text{where batter_runs = 6}$$

## Bowling KPIs

### 7. Wickets

**Definition:** Count of dismissals valid for a bowler as the wicket-taking credit. For standard IPL delivery data, include bowler-credited dismissal types such as caught, bowled, lbw, stumped, caught and bowled, and hit wicket. Exclude run out, retired hurt, obstructing the field, and retired out unless a future documented convention explicitly changes the rule.

$$\text{Wickets} = \sum \text{bowler-credited dismissals}$$

Obstructing the field is not a bowler wicket. Timed out and retired out are not bowler wickets. This implementation should validate the exact dismissal types in the loaded dataset.

### 8. Bowling Runs Conceded

**Definition:** Runs charged to the bowler. In standard ball-by-ball data this includes bowler_runs, which excludes byes and leg byes but includes wide and no-ball runs charged to the bowler.

$$\text{Runs Conceded} = \sum \text{bowler_runs}$$

The IPL dataset's `bowler_runs` field should be used to remain consistent with delivery-level source data.

### 9. Overs Bowled

**Definition:** Legal-ball overs represented as a decimal by the loader/reporting view.

$$\text{Overs} = \frac{\text{valid legal balls bowled}}{6}$$

For display, overs may use cricket notation such as 10.2. For arithmetic calculations, `overs_decimal = legal_balls / 6`.

Wides and no-balls: no-balls count toward bowler deliveries and bowler runs but are not legal balls. Wides are not legal balls. The dataset has legacy name differences for field names and should be checked before coding.

### 10. Bowling Economy

**Definition:** Runs conceded per over.

$$\text{Bowling Economy} = \frac{\text{Runs Conceded}}{\text{Overs Bowled (decimal)}}$$

Equivalent implementation:

$$\text{Bowling Economy} = \frac{\text{Runs Conceded} \times 6}{\text{Legal Balls Bowled}}$$

If there are no valid legal balls, economy is `NULL`.

### 11. Bowling Average

**Definition:** Runs conceded per bowler-credited wicket.

$$\text{Bowling Average} = \frac{\text{Runs Conceded}}{\text{Wickets}}$$

If wickets are zero, bowling average is `NULL`.

### 12. Bowling Strike Rate

**Definition:** Balls bowled per wicket.

$$\text{Bowling Strike Rate} = \frac{\text{Number of Deliveries Bowled}}{\text{Wickets}}$$

For the standard definition, wides and no-balls are deliveries bowled by the bowler and count in the ball denominator. If wickets are zero, bowling strike rate is `NULL`.

## Top Performers by Season

### Top Run-Scorer

Rank batters by total batter runs within each season:

$$\text{Season Batting Rank} = \text{RANK\text()(Partition By Season, Order By Total Runs DESC)}$$

The reporting query may return the top 10 rows. Ties receive equal rank values. Separate tied-player rows must both be returned if using `RANK()` or `DENSE_RANK()` with filtering. The choice must be consistent across Python and SQL.

### Top Wicket-Taker

Rank bowlers by bowler-credited wickets within each season:

$$\text{Season Bowling Rank} = \text{RANK\text()(Partition By Season, Order By Wickets DESC)}$$

If wickets are tied, rank ties by deterministic player name only in presentation, if and only if the final result is required to contain exactly 10 batters/bowlers rather than all tied players. The KPI report must identify this tie policy.

## Not-Out and Dismissal Rule

For a player in a match innings:

- `is_not_out = 1` when the player bats in that innings and has no dismissal record;
- `is_not_out = 0` when the player is the dismissed batter in that innings;
- A player not present in the delivery's batter field has no batting innings and should not be counted.

Dismissals in which the player is named in `player_dismissed` are used for batting dismissal counts. The cleaning script must validate player-dismissal names against the player dimension or log unmatched names.

## Missing and Invalid Data Policy

- Null player, team, season, or match keys are investigated and logged.
- Missing `ball` values or values that cannot form a valid ball sequence are excluded from balls-faced and balls-bowled calculations.
- The data-quality report records source counts, cleaned counts, duplicates removed, and every category of null or invalid value handled.
- Missing numerical values are never silently converted to zero for averages or rates; KPI null rules apply.

## Presentation Rounding

- Batting and bowling averages: 2 decimal places.
- Strike and economy rates: 2 decimal places.
- Rankings: integer rank values.
- Raw totals: integer values.
- No rounding is applied to ranking or denominator calculations before the final formatted output.
