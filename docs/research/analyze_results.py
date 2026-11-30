#!/usr/bin/env python3
"""Tổng hợp compare-*.jsonl + gbest-*.json thành bảng markdown và kiểm định.

Dùng: python docs/research/analyze_results.py [thư mục raw]
Mặc định: experiments/results/raw
"""

import glob
import json
import math
import os
import random
import statistics
import sys


def load_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def latest(pattern):
    files = sorted(glob.glob(pattern))
    return files[-1] if files else None


def norm_cdf(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            out[order[k]] = avg
        i = j + 1
    return out


def mannwhitney(a, b):
    """U, z hiệu chỉnh ties, p hai phía (xấp xỉ chuẩn)."""
    n1, n2 = len(a), len(b)
    if n1 == 0 or n2 == 0:
        return None
    combined = a + b
    r = ranks(combined)
    r1 = sum(r[:n1])
    u1 = r1 - n1 * (n1 + 1) / 2.0
    mu = n1 * n2 / 2.0
    counts = {}
    for v in combined:
        counts[v] = counts.get(v, 0) + 1
    tie = sum(t ** 3 - t for t in counts.values())
    n = n1 + n2
    var = n1 * n2 / 12.0 * ((n + 1) - tie / (n * (n - 1))) if n > 1 else 0.0
    z = (u1 - mu) / math.sqrt(var) if var > 0 else 0.0
    p = 2.0 * (1.0 - norm_cdf(abs(z)))
    return u1, z, min(1.0, p)


def cliffs_delta(a, b):
    if not a or not b:
        return None
    gt = sum(1 for x in a for y in b if x > y)
    lt = sum(1 for x in a for y in b if x < y)
    return (gt - lt) / (len(a) * len(b))


def bootstrap_median_diff(a, b, n=10000, seed=42):
    rng = random.Random(seed)
    diffs = []
    for _ in range(n):
        sa = [rng.choice(a) for _ in a]
        sb = [rng.choice(b) for _ in b]
        diffs.append(statistics.median(sa) - statistics.median(sb))
    diffs.sort()
    return diffs[int(0.025 * n)], diffs[int(0.975 * n)]


def method_rows(raw_dir, method):
    f = latest(os.path.join(raw_dir, f"compare-*-{method}.jsonl"))
    if not f:
        return [], None
    rows = [r for r in load_jsonl(f) if r.get("note") != "calibration"]
    return rows, f


def pso_rows(raw_dir):
    f = latest(os.path.join(raw_dir, "pso-*.jsonl"))
    return (load_jsonl(f), f) if f else ([], None)


def summary_table(name, rows):
    p95 = [r["metrics"]["p95_ms"] for r in rows if r["metrics"].get("p95_ms") is not None]
    fvals = [r["F"] for r in rows if math.isfinite(r["F"])]
    if not p95:
        return None
    vec = rows[-1]["x"]
    cpu = sum(v[0] for v in vec.values())
    ram = sum(v[1] for v in vec.values())
    return {
        "method": name,
        "n": len(p95),
        "cpu": cpu,
        "ram": ram,
        "p95_median": statistics.median(p95),
        "p95_mean": statistics.mean(p95),
        "p95_min": min(p95),
        "p95_max": max(p95),
        "F": statistics.mean(fvals) if fvals else float("nan"),
        "p95": p95,
        "F_list": fvals,
    }


def main():
    raw_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "experiments", "results", "raw")
    data = {}
    for m in ("fixed", "rule", "validate"):
        rows, path = method_rows(raw_dir, m)
        if rows:
            data[m] = summary_table(m, rows)
            print(f"# {m}: {path} ({len(rows)} runs)")
    if not data:
        raise SystemExit(f"không thấy compare-*.jsonl trong {raw_dir}")

    base = data.get("fixed")
    print("\n| Phương án | n | CPU | RAM | P95 median | P95 mean | min–max | F mean |")
    print("|---|---|---|---|---|---|---|---|")
    for m, d in data.items():
        print(f"| {m} | {d['n']} | {d['cpu']:.2f} | {int(d['ram'])} | "
              f"{d['p95_median']:.2f} | {d['p95_mean']:.2f} | "
              f"{d['p95_min']:.2f}–{d['p95_max']:.2f} | {d['F']:.4f} |")

    if base:
        print("\n## So với cố định (Mann–Whitney U, Cliff's delta, bootstrap 95% CI)")
        print("| Phương án | U | p | Cliff's delta | Δmedian P95 (CI 95%) |")
        print("|---|---|---|---|---|")
        for m, d in data.items():
            if m == "fixed":
                continue
            u, z, p = mannwhitney(d["p95"], base["p95"])
            delta = cliffs_delta(d["p95"], base["p95"])
            lo, hi = bootstrap_median_diff(d["p95"], base["p95"])
            print(f"| {m} | {u:.1f} | {p:.4f} | {delta:+.3f} | "
                  f"{d['p95_median'] - base['p95_median']:+.2f} ({lo:+.2f}; {hi:+.2f}) |")

    gb = latest(os.path.join(raw_dir, "gbest-*.json"))
    if gb:
        with open(gb, encoding="utf-8") as f:
            g = json.load(f)
        print(f"\n# gbest: {gb}")
        print(f"- vector: {g.get('gbest')}")
        print(f"- F: {g.get('gbest_F')}")
        print(f"- evaluations: {g.get('evaluations')}")
        print(f"- wall_s: {g.get('wall_s')} (search_s={g.get('search_s')}, "
              f"per_eval_s={g.get('per_eval_s')})")

    prow, ppath = pso_rows(raw_dir)
    if prow:
        print(f"\n# pso: {ppath} ({len(prow)} eval)")
        best = min(prow, key=lambda r: r["F"])
        print(f"- best F={best['F']:.4f} at x={best['x']}")


if __name__ == "__main__":
    main()
