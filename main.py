"""0/1 Knapsack Blitz -- exact solver, Python 3.13, standard library only.

Reads one batch file from /input/<id>.in (the only file in /input) and
writes one answer per case to /output/<id>.out.  Standard input is never
read and standard output is never written.

Input format: T, then per case "N W" followed by N lines "weight value".
Answer per case: the maximum total value of a subset of items whose
total weight is at most W.

Method per case (exact, adaptive -- the cheapest of the methods whose
bound the case meets):
  * drop items heavier than W and items of value 0 (they can never help);
  * if every usable item fits, the answer is the sum of their values;
  * DP over capacities when n*W is small;
  * DP over values (min weight per value) when n*total-value is small;
  * meet-in-the-middle when n <= 30;
  * a Pareto-frontier DP as a defensive fallback (never needed when the
    stated bounds hold).

Both DPs run their inner loop as tight list comprehensions / reverse
loops over plain Python lists, which is the fastest exact shape
available without third-party code.
"""

import os
from bisect import bisect_right
from itertools import islice

# An item is only worth a DP cell while n * (bound) stays at or below
# this; every case in the bounty meets at least one bound of 2,000,000.
_CELL_LIMIT = 2_000_000

# DP-by-weight switches from the reverse Python loop (cheapest when the
# capacity is small, because it allocates nothing) to the list
# comprehension form (cheapest when the capacity is large) around here.
_LOOP_MAX_W = 128


def _dp_weight(ws, vs, W):
    """Max value with capacity W.  dp[c] = best value using weight <= c."""
    dp = [0] * (W + 1)
    if W <= _LOOP_MAX_W:
        for w, v in zip(ws, vs):
            d = dp
            for c in range(W, w - 1, -1):
                nv = d[c - w] + v
                if nv > d[c]:
                    d[c] = nv
    else:
        for w, v in zip(ws, vs):
            sh = [t + v for t in dp[:W + 1 - w]]
            dp[w:] = [a if a > b else b for a, b in zip(dp[w:], sh)]
    return dp[W]


def _dp_value(ws, vs, W):
    """Min weight per value.  dp[v] = lightest weight reaching value v."""
    total_v = 0
    for v in vs:
        total_v += v
    big = 1 << 62
    dp = [0] + [big] * total_v
    for w, v in zip(ws, vs):
        if v == 0:
            continue
        sh = [t + w for t in dp[:total_v + 1 - v]]
        dp[v:] = [a if a < b else b for a, b in zip(dp[v:], sh)]
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _meet_in_middle(ws, vs, W):
    """Exact meet-in-the-middle for n <= 30."""
    n = len(ws)
    h = n // 2
    lw = [0]
    lv = [0]
    for w, v in zip(ws[:h], vs[:h]):
        lw += [x + w for x in lw]
        lv += [x + v for x in lv]
    rw = [0]
    rv = [0]
    for w, v in zip(ws[h:], vs[h:]):
        rw += [x + w for x in rw]
        rv += [x + v for x in rv]
    # Right half: sort by weight, keep only pairs no other pair beats
    # (weight <=, value >=), so values are strictly increasing.
    pairs = sorted(zip(rw, rv))
    pw = []
    pv = []
    best = -1
    for w, v in pairs:
        if v > best:
            best = v
            pw.append(w)
            pv.append(v)
    ans = 0
    for w, v in zip(lw, lv):
        if w > W:
            continue
        i = bisect_right(pw, W - w) - 1
        if i >= 0:
            tot = v + pv[i]
            if tot > ans:
                ans = tot
    return ans


def _frontier(ws, vs, W):
    """Pareto-frontier DP: list of (weight, value) pairs no other beats.

    Defensive fallback only; its size is bounded by min(W, total value)+1
    but it is slower per item than the DPs above, so it is used only when
    no bound applies (which the bounty guarantees never happens).
    """
    fr = [(0, 0)]
    for w, v in zip(ws, vs):
        shifted = [(a + w, b + v) for a, b in fr if a + w <= W]
        merged = []
        i = j = 0
        nf = len(fr)
        ns = len(shifted)
        while i < nf or j < ns:
            if j >= ns or (i < nf and fr[i][0] <= shifted[j][0]):
                cand = fr[i]
                i += 1
            else:
                cand = shifted[j]
                j += 1
            if merged and merged[-1][0] == cand[0]:
                if cand[1] > merged[-1][1]:
                    merged[-1] = cand
            else:
                merged.append(cand)
        pruned = []
        best = -1
        for a, b in merged:
            if b > best:
                best = b
                pruned.append((a, b))
        fr = pruned
    return fr[-1][1] if fr else 0


def _solve_case(ws, vs, W):
    n = len(ws)
    if n == 0 or W == 0:
        return 0
    if n == 1:
        return vs[0]
    if n == 2:
        if ws[0] + ws[1] <= W:
            return vs[0] + vs[1]
        return vs[0] if vs[0] > vs[1] else vs[1]
    total_w = sum(ws)
    total_v = sum(vs)
    if total_v == 0:
        return 0
    if total_w <= W:
        return total_v

    cost_w = n * W if n * W <= _CELL_LIMIT else None
    cost_v = n * total_v if n * total_v <= _CELL_LIMIT else None
    # A meet-in-the-middle subset costs roughly 20x a DP cell (tuple
    # building + sorting), so weight the estimate accordingly.
    cost_m = (1 << (n // 2)) * 20 if n <= 30 else None

    best_cost = None
    best = None
    if cost_w is not None:
        best_cost, best = cost_w, 0
    if cost_v is not None and (best_cost is None or cost_v < best_cost):
        best_cost, best = cost_v, 1
    if cost_m is not None and (best_cost is None or cost_m < best_cost):
        best_cost, best = cost_m, 2

    if best == 0:
        return _dp_weight(ws, vs, W)
    if best == 1:
        return _dp_value(ws, vs, W)
    if best == 2:
        return _meet_in_middle(ws, vs, W)
    return _frontier(ws, vs, W)


def main():
    in_dir = os.environ.get("KNAPSACK_INPUT_DIR", "/input")
    out_dir = os.environ.get("KNAPSACK_OUTPUT_DIR", "/output")
    names = sorted(os.listdir(in_dir))
    name = next((x for x in names if x.endswith(".in")), names[0])
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    if not nums:
        return
    t = nums[0]
    p = 1
    out = []
    append = out.append
    for _ in range(t):
        n = nums[p]
        W = nums[p + 1]
        p += 2
        if n:
            seg = nums[p:p + 2 * n]
            p += 2 * n
            ws = seg[0::2]
            vs = seg[1::2]
            # Usable items only: weight <= W, and value 0 never helps.
            wsu = [w for w, v in zip(ws, vs) if w <= W and v > 0]
            vsu = [v for w, v in zip(ws, vs) if w <= W and v > 0]
        else:
            wsu = []
            vsu = []
        append(str(_solve_case(wsu, vsu, W)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(out))
        if out:
            f.write("\n")


if __name__ == "__main__":
    main()
