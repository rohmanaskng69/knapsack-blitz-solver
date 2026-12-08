#!/usr/bin/env python3
"""Knapsack Blitz -- adaptive exact 0/1 knapsack solver.

Reads one batch of cases from /input/<id>.in (the only file in /input) and
writes one answer line per case to /output/<id>.out.  When /input holds no
.in file (local runs), it reads stdin and writes stdout instead.

Method, picked per case by estimated cost (all exact, all deterministic):
  * all usable items fit            -> their total value (one pass, no DP)
  * DP over capacities (weight)     -> list-comprehension DP, O(n*W) cells
  * DP over values                  -> min-weight DP, O(n*V) cells
  * meet in the middle (n <= ~34)   -> subset lists + sort + bisect
Items heavier than W or worth 0 never help and are dropped first.
Standard library only; no network; deterministic output.
"""

import os
from bisect import bisect_right

INF = 1 << 62


def dp_weight(items, W):
    """Max value with capacity W; items are (weight, value), all usable."""
    dp = [0] * (W + 1)
    for w, v in items:
        # RHS is built whole from the old dp before assignment, so each
        # item is used at most once.  List comprehension beats an explicit
        # reversed loop by ~3x in CPython.
        dp[w:] = [a if a >= b + v else b + v for a, b in zip(dp[w:], dp)]
    return dp[W]


def dp_value(items, total_value, W):
    """Max value; dp[v] = least weight reaching exactly value v."""
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    cur = 0  # total value of items processed so far; dp beyond cur is INF
    for w, v in items:
        # Only values up to cur + v can change: the slice shrinks the
        # work from n * V to about n * V / 2.  (cur + 1 entries: values
        # v .. cur + v inclusive.)
        seg = dp[v:cur + v + 1]
        dp[v:cur + v + 1] = [a if a <= b + w else b + w for a, b in zip(seg, dp)]
        cur += v
    best = 0
    for v, d in enumerate(dp):
        if d <= W:
            best = v
    return best


def _subsets(part, W):
    """All (weight, value) pairs of a part's subsets that fit in W."""
    subs = [(0, 0)]
    for w, v in part:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
    return subs


def meet_in_middle(items, W):
    """Exact meet in the middle; n is small (<= ~34) when called."""
    half = len(items) // 2
    right = _subsets(items[half:], W)
    right.sort()
    # Pareto frontier of the right half: strictly increasing weights with
    # strictly increasing best values; a heavier pair that is worth no
    # more than a lighter one can never be part of an optimum.
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in _subsets(items[:half], W):
        j = bisect_right(rw, W - w) - 1
        if j >= 0:
            tot = v + rv[j]
            if tot > ans:
                ans = tot
    return ans


def pareto_dp(items, W):
    """Fallback exact method: Pareto frontier of (weight, value) pairs.

    Used only when a case meets none of the four cheap bounds (the brief
    guarantees that never happens); it never allocates a W-sized array.
    """
    frontier = [(0, 0)]
    for w, v in items:
        cand = [(fw + w, fv + v) for fw, fv in frontier if fw <= W - w]
        if not cand:
            continue
        merged = sorted(frontier + cand)
        pruned = []
        best = -1
        for fw, fv in merged:
            if fv > best:
                best = fv
                pruned.append((fw, fv))
        frontier = pruned
    return frontier[-1][1] if frontier else 0


def solve_case(items, W, sum_w, sum_v):
    """items: usable (weight <= W, value > 0) pairs; sum_w/sum_v their sums."""
    n = len(items)
    if n == 0:
        return 0
    if sum_w <= W:
        return sum_v
    # Top-k per weight group: at most W // w items of weight w can ever
    # fit, so only the W // w most valuable of each weight can be used.
    # (Swapping a used item for a higher-valued one of the same weight
    # never hurts.)  This collapses huge-N / small-W cases; skipped unless
    # it actually shrinks the item list.
    if n >= 500:
        groups = {}
        for w, v in items:
            g = groups.get(w)
            if g is None:
                groups[w] = [v]
            else:
                g.append(v)
        kept = []
        for w, vs in groups.items():
            k = W // w
            if len(vs) > k:
                vs.sort(reverse=True)
                vs = vs[:k]
            kept.extend((w, v) for v in vs)
        if len(kept) < n:
            items = kept
            n = len(items)
            sum_w = sum(w for w, _ in items)
            sum_v = sum(v for _, v in items)
            if sum_w <= W:
                return sum_v
    # Pick the cheapest exact method by estimated cell/subset count.
    # (No dominance filter: in 0/1 knapsack a "dominated" item can still
    # belong to the optimum together with its dominator, so dropping it
    # would be wrong -- verified against brute force.)
    cost_w = n * W
    cost_v = n * sum_v
    if n <= 34:
        cost_m = (1 << ((n + 1) // 2)) * 6
    else:
        cost_m = 1 << 62
    # Guard: never allocate a W-sized array when no bound makes it cheap.
    # The brief guarantees every case meets a bound; if one somehow does
    # not, the Pareto frontier still answers exactly without blowing memory.
    if cost_w > 3_000_000 and cost_v > 3_000_000 and cost_m > 3_000_000:
        return pareto_dp(items, W)
    if cost_w <= cost_v and cost_w <= cost_m:
        return dp_weight(items, W)
    if cost_v <= cost_m:
        return dp_value(items, sum_v, W)
    return meet_in_middle(items, W)


def solve_all(nums):
    """nums: flat ints, T then per case N, W, then N weight/value pairs."""
    p = 0
    t = nums[p]
    p += 1
    out = []
    for _ in range(t):
        n_in, W = nums[p], nums[p + 1]
        p += 2
        items = []
        sum_w = 0
        sum_v = 0
        for _ in range(n_in):
            w = nums[p]
            v = nums[p + 1]
            p += 2
            if w <= W and v:
                items.append((w, v))
                sum_w += w
                sum_v += v
        out.append(str(solve_case(items, W, sum_w, sum_v)))
    return "\n".join(out) + "\n"


def main():
    in_dir = "/input"
    out_dir = "/output"
    in_path = None
    if os.path.isdir(in_dir):
        for name in sorted(os.listdir(in_dir)):
            if name.endswith(".in"):
                in_path = os.path.join(in_dir, name)
                break
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
        result = solve_all(list(map(int, data.split())))
        stem = os.path.basename(in_path)[:-3]
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, stem + ".out"), "w") as f:
            f.write(result)
    else:
        import sys
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve_all(list(map(int, data.split()))))


if __name__ == "__main__":
    main()
