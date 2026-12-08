# knapsack-blitz-solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rohmanaskng69/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rohmanaskng69/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An adaptive exact 0/1 knapsack solver in Python 3.13, standard library only. It reads a batch of cases from `/input/<id>.in` (one test per run) and writes one optimal value per line to `/output/<id>.out`. For local runs with no `/input` directory it reads stdin and writes stdout instead.

## How it wins on speed

Every case is guaranteed to meet at least one of four bounds, and the solver picks the cheapest exact method per case by estimated cost:

- **All items fit** — one pass, answer is the total value. This alone settles the 15,000-item cases.
- **DP over capacities** — list-comprehension DP, O(n·W) cells.
- **DP over values** — min-weight DP with a shrinking slice (about half the work of a full DP), O(n·V) cells.
- **Meet in the middle** — subset lists + sort + bisect, for n ≤ ~34 with huge weights and values.
- **Top-k per weight group** — at most W//w items of weight w can ever fit, so huge-N / small-W cases collapse from 20,000 items to a few hundred before any DP runs.
- **Pareto-frontier fallback** — exact, never allocates a W-sized array, used only if a case somehow meets no bound.

Wrong turns the benchmarks caught: a "dominance" filter (dropping an item when another is no heavier and worth no less) is *invalid* for 0/1 knapsack — the dominated item can still belong to the optimum together with its dominator — and brute-force tests proved it. It was removed.

## Run it

```sh
python3 main.py < cases.in
```

Input format: first line T, then per case a line `N W`, then N lines `weight value`. Output: one line per case, the maximum total value within capacity W. Exact and deterministic.

## Benchmarks (local, CPython 3.12; grader runs ~4–5x slower)

Verified exact against brute force (300 small cases), naive DP (60 medium cases), a Pareto-frontier solver, and all 4 public examples byte-for-byte — in both stdin mode and `/input` file mode. Two runs over the same input write byte-identical output, as the grader requires.

| Synthetic hidden-test replica | Solve time | vs naive DP |
|---|---:|---:|
| 1,500 small cases (N≤12, W≤60) | 0.007s | 1.4x |
| 3× 15,000 items, all fit | 0.003s | naive cannot run (W up to 10^18) |
| N=20,000, W=4,000 (250 usable) | 0.043s | 1.2x |
| 40 mixed cases | 0.012s | naive cannot run (huge W) |
| Meet in the middle, N=26/28/30 | 0.071s | naive cannot run (huge W) |
| N=150, W=8,000 | 0.063s | 1.4x |
| N=20,000, W=60 | 0.007s | 7.4x |
| Practice, 20 cases (N 80–120, W 500–800) | 0.069s | 1.2x |
| 2× N=500, values 1–4, huge W | 0.063s | naive cannot run (huge W) |

Total solve time over the whole synthetic hidden suite: **0.338s**.

---

<sub>Entered on [make.fun](https://make.fun/?ref=rohmanaskng69&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
