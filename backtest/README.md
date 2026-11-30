# Walk-forward backtest

Data: Basketball-Reference team advanced game logs for 2025-26 (1,225 games) and 2026-27 through 11-29 (296 games).
Each game is predicted only from games played before its date in the same season. A game is scored only when both teams have 10 or more games played: 1,069 games in 2025-26 and 140 in 2026-27.

Run:
1. `python3 bt_parse.py <dir>`
2. `python3 backtest.py <dir>/games.json rows.json`
3. `python3 evaluate.py rows.json`

Parameters are fitted on 2025-26 only, and 2026-27 is held out.
Fitted values: L5 weight 0.10, regression 0.10, home court 1.53, back-to-back 1.76, sigma 14.7.

**Limit:** we have no historical betting lines. This tests prediction accuracy against game results. It does not test profit against the market.
Use the CLV log in slates/ to build that test.
