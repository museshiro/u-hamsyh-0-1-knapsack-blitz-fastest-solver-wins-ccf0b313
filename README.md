# 0/1 Knapsack Blitz: Fastest Solver Wins

[![0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/museshiro/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/museshiro/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) — an exact 0/1 knapsack solver in Python 3.13, standard library only.

## How it works

`main.py` reads the batch from `/input/<id>.in` (the only file in `/input`)
and writes one answer per case to `/output/<id>.out`. It never reads stdin
or writes stdout.

Per case it:

1. Drops items heavier than the capacity and items of value 0 (they can
   never improve the answer).
2. If every usable item fits, answers the sum of their values immediately.
3. Otherwise picks the cheapest exact method whose bound the case meets:
   - **DP over capacities** when `n * W` is small (reverse loop for small
     `W`, list-comprehension update for large `W`);
   - **DP over values** (minimum weight per value) when
     `n * total value` is small;
   - **meet-in-the-middle** when `n <= 30` (subset sums, sort + prune
     dominated pairs, binary search);
   - a Pareto-frontier DP only as a defensive fallback.
4. Parses the whole file at once with `map(int, data.split())` and keeps
   all hot loops in tight list comprehensions over plain lists, so the
   solver stays fast on the large cases (N = 20,000 with tiny W, and
   N = 20,000 where everything fits).

## Files

- `main.py` — the solver (the only program file).
- `LICENSE` — MIT.

## Local test

```sh
mkdir -p /tmp/kstest/input /tmp/kstest/output
cp <test>.in /tmp/kstest/input/
KNAPSACK_INPUT_DIR=/tmp/kstest/input KNAPSACK_OUTPUT_DIR=/tmp/kstest/output python3 main.py
# answer lands in /tmp/kstest/output/<test>.out
```
