# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/123adong/knapsack-20261208/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/123adong/knapsack-20261208/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in pure Python 3.13 (standard library only).

## How it works

`main.py` reads the batch in `$MAKEFUN_INPUT_DIR` (default `/input`) and
writes one answer line per case to `$MAKEFUN_OUTPUT_DIR/<id>.out`.

Per case it drops unusable items (weight > W) and zero-value items, then
picks the cheapest exact method the case's bounds allow:

- every usable item fits → sum of values
- n × W ≤ 2,000,000 → DP over capacities
- n × total value ≤ 2,000,000 → DP over values (min weight per value)
- n ≤ 30 → meet in the middle
- otherwise → exact Pareto-frontier DP (safety net)

Both DPs use tight explicit loops for narrow tables (width ≤ 256) and
single list comprehensions for wide ones — measured faster than `map()`
or a plain loop in both regimes. A brute-force fuzz test (800 random
cases, including W = 0, 10¹² and 10¹⁸) matches an independent reference
exactly, and all four methods agree on 120 cross-checked cases.
