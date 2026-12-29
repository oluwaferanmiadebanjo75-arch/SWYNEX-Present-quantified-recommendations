#!/usr/bin/env python3
"""SWYNEX Task 4: rank three margin improvements and estimate their impact (illustrative scenarios, not forecasts).
Reads retail-sales-clean.csv (Task 1 output). Writes recommendations.csv. Stops with an error message (exit code 1) if the input is missing or has no valid rows."""
import csv, sys
from collections import defaultdict
def load(path):
    try: rows = list(csv.DictReader(open(path, newline="")))
    except FileNotFoundError: raise SystemExit(f"ERROR: input not found: {path}")
    out = []
    for r in rows:
        try:
            q, p, k, x = int(r["quantity"]), float(r["unit_price"]), float(r["unit_cost"]), int(r["returned"])
            if q <= 0 or p < 0 or k < 0 or x not in (0, 1) or not r["category"] or not r["region"]: continue
        except (ValueError, KeyError): continue
        out.append(dict(c=r["category"], g=r["region"], q=q, p=p, k=k, x=x))
    if not out: raise SystemExit("ERROR: no valid rows in the input")
    return out
def analyse(rows):
    def agg(a):
        ns = sum(o["q"] * o["p"] for o in a if not o["x"]); cg = sum(o["q"] * o["k"] for o in a if not o["x"])
        return dict(ns=ns, cg=cg, gp=ns - cg, mg=(ns - cg) / ns if ns else None, rr=sum(o["x"] for o in a) / len(a))
    base = agg(rows); by = lambda key: {v: agg([o for o in rows if o[key] == v]) for v in {o[key] for o in rows}}
    cat, reg = by("c"), by("g")
    low_cat = sorted(cat, key=lambda c: cat[c]["mg"])[:2]; low_reg = sorted(reg, key=lambda g: reg[g]["mg"])[:2]; hi_ret = sorted(cat, key=lambda c: -cat[c]["rr"])[:2]
    sub = [o for o in rows if o["c"] in low_cat and not o["x"]]
    ns_c = sum(o["q"] * o["p"] for o in sub); cg_c = sum(o["q"] * o["k"] for o in sub)
    d1 = 0.01 * ns_c; d1_vol = 0.98 * (1.01 * ns_c - cg_c) - (ns_c - cg_c)
    cg_r = sum(o["q"] * o["k"] for o in rows if o["g"] in low_reg and not o["x"]); d2 = 0.02 * cg_r
    ret = [o for o in rows if o["c"] in hi_ret and o["x"]]
    rs, rg = sum(o["q"] * o["p"] for o in ret) / 3, sum(o["q"] * (o["p"] - o["k"]) for o in ret) / 3
    opts = [dict(action=f"Raise prices 1% on {' and '.join(sorted(low_cat))} (the two lowest-margin categories)", assumption="Volume unchanged; cost unchanged. If volume fell 2%, the gain would be " + f"{d1_vol:,.0f}", d_ns=d1, d_gp=d1),
            dict(action=f"Negotiate 2% lower unit costs for {' and '.join(sorted(low_reg))} (the two lowest-margin regions)", assumption="Prices and volume unchanged; applies to non-returned sales", d_ns=0.0, d_gp=d2),
            dict(action=f"Cut returns by one third in {' and '.join(sorted(hi_ret))} (the two highest return rates)", assumption="Recovered orders sell at the same price and cost as the returned ones", d_ns=rs, d_gp=rg)]
    for o in opts: o["new_mg"] = (base["gp"] + o["d_gp"]) / (base["ns"] + o["d_ns"]); o["uplift"] = o["d_gp"] / base["gp"]
    opts.sort(key=lambda o: -o["d_gp"]); return base, opts, d1_vol
def main(path="retail-sales-clean.csv"):
    base, opts, d1v = analyse(load(path))
    with open("recommendations.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["rank", "action", "assumption", "extra_net_sales", "extra_gross_profit", "new_gross_margin", "gross_profit_uplift"])
        for i, o in enumerate(opts, 1): w.writerow([i, o["action"], o["assumption"], f"{o['d_ns']:.2f}", f"{o['d_gp']:.2f}", f"{o['new_mg']:.4f}", f"{o['uplift']:.4f}"])
    print(f"OBSERVED baseline: net sales {base['ns']:,.2f}, gross profit {base['gp']:,.2f}, margin {base['mg']*100:.1f}%, return rate {base['rr']*100:.1f}%")
    for i, o in enumerate(opts, 1): print(f"{i}. {o['action']}: +{o['d_gp']:,.2f} gross profit, margin {o['new_mg']*100:.2f}% (+{o['uplift']*100:.1f}% profit). {o['assumption']}")
if __name__ == "__main__": main(*sys.argv[1:])
