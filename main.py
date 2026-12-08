"""Exact 0/1 knapsack solver.

Reads the single batch file in $MAKEFUN_INPUT_DIR (default /input) and
writes one answer line per case to $MAKEFUN_OUTPUT_DIR/<id>.out.

Per case, after dropping unusable / zero-value / dominated items, it
picks the cheapest exact method the case's bounds allow:
  * every usable item fits            -> sum of values
  * n * W <= 2,000,000                -> DP over capacities
  * n * total_value <= 2,000,000      -> DP over values (min weight)
  * n <= 30                           -> meet in the middle
  * otherwise                         -> exact Pareto-frontier DP
The two DPs run on C-speed list comprehensions for wide tables and on
tight explicit loops for narrow ones (measured: loops win when the
table is narrow, comprehensions when it is wide).
"""

import os
from bisect import bisect_right

LIMIT = 2000000


def _dp_weight(items, W):
    """Max value with total weight <= W. dp[c] is best value at capacity c."""
    dp = [0] * (W + 1)
    if W <= 256:
        for w, v in items:
            d = dp
            for c in range(W, w - 1, -1):
                nv = d[c - w] + v
                if nv > d[c]:
                    d[c] = nv
    else:
        for w, v in items:
            dp[w:] = [a if a >= b else b for a, b in
                      zip(dp[w:], [x + v for x in dp[:W + 1 - w]])]
    return dp[W]


def _dp_value(items, W, total_v):
    """Min weight to reach each value; answer is the largest value whose
    min weight fits in W."""
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    if total_v <= 256:
        for w, v in items:
            d = dp
            for c in range(total_v, v - 1, -1):
                nw = d[c - v] + w
                if nw < d[c]:
                    d[c] = nw
    else:
        for w, v in items:
            dp[v:] = [a if a <= b else b for a, b in
                      zip(dp[v:], [x + w for x in dp[:total_v + 1 - v]])]
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def _mitm(items, W):
    """Meet in the middle for n <= 30."""
    n = len(items)
    half = n // 2
    left = items[:half]
    right = items[half:]

    subs = [(0, 0)]
    for w, v in left:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
    subs.sort()
    pw = []
    pv = []
    best = -1
    for sw, sv in subs:
        if sv > best:
            pw.append(sw)
            pv.append(sv)
            best = sv

    ans = 0
    subs_r = [(0, 0)]
    for w, v in right:
        subs_r += [(sw + w, sv + v) for sw, sv in subs_r if sw + w <= W]
    for sw, sv in subs_r:
        i = bisect_right(pw, W - sw) - 1
        if i >= 0:
            tot = sv + pv[i]
            if tot > ans:
                ans = tot
    return ans


def _pareto(items, W):
    """Exact frontier DP; only a safety net for cases meeting no bound."""
    front = [(0, 0)]
    for w, v in items:
        merged = sorted(front + [(sw + w, sv + v) for sw, sv in front
                                 if sw + w <= W])
        pruned = []
        best = -1
        for sw, sv in merged:
            if sv > best:
                pruned.append((sw, sv))
                best = sv
        front = pruned
    return front[-1][1] if front else 0


def solve_one(items, W):
    """items: list of (weight, value). Returns the max total value."""
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    # NOTE: single-item dominance pruning is NOT valid for 0/1 knapsack
    # (e.g. (4,40) dominates (6,30), yet the optimum takes both), so the
    # usable list is used as-is.
    pruned = usable
    total_w = 0
    total_v = 0
    for w, v in pruned:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    n = len(pruned)
    cw = n * W if n * W <= LIMIT else None
    cv = n * total_v if n * total_v <= LIMIT else None
    if cw is not None and (cv is None or cw <= cv):
        return _dp_weight(pruned, W)
    if cv is not None:
        return _dp_value(pruned, W, total_v)
    if n <= 30:
        return _mitm(pruned, W)
    return _pareto(pruned, W)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    os.makedirs(out_dir, exist_ok=True)
    for name in names:
        with open(os.path.join(in_dir, name), "rb") as f:
            nums = list(map(int, f.read().split()))
        t = nums[0]
        idx = 1
        out = []
        for _ in range(t):
            n = nums[idx]
            W = nums[idx + 1]
            idx += 2
            items = [(nums[idx + 2 * k], nums[idx + 2 * k + 1])
                     for k in range(n)]
            idx += 2 * n
            out.append(str(solve_one(items, W)))
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
            f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
