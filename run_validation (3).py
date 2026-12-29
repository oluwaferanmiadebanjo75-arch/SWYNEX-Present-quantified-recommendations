#!/usr/bin/env python3
"""Validation for SWYNEX Task 4. Writes validation-log.csv (SWYNEX template columns).
Expected values for the real data come from an independent pandas calculation and from the Task 2 reference (kpi_summary.csv);
the synthetic files (synthetic_*.csv, SYNTHETIC) have hand-calculated answers shown in the README.
Run: python run_validation.py"""
import csv, subprocess, sys, tempfile
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent
HDR = "order_id,date,region,category,quantity,unit_price,unit_cost,returned"
results = []
def run(inp):
    d = Path(tempfile.mkdtemp())
    r = subprocess.run([sys.executable, str(ROOT / "recommendations.py"), str(inp)], cwd=d, capture_output=True, text=True)
    rec = list(csv.DictReader(open(d / "recommendations.csv"))) if (d / "recommendations.csv").exists() else []
    return r, rec
def log(tid, case, exp, obs, ok, ev): results.append([tid, case, exp, obs, "PASS" if ok else "FAIL", ev]); print(f"{tid} [{'PASS' if ok else 'FAIL'}] {case}\n  expected: {exp}\n  observed: {obs}\n")
close = lambda a, b, t=0.005: abs(float(a) - float(b)) <= t
# ---- synthetic inputs
(ROOT / "synthetic_handcalc.csv").write_text("\n".join([HDR,
 "H1,2026-01-05,X,Alpha,10,100,80,0", "H2,2026-01-06,X,Alpha,10,100,80,1", "H3,2026-01-07,Y,Beta,10,100,60,0", "H4,2026-01-08,Y,Beta,10,100,60,0",
 "H5,2026-01-09,Z,Gamma,10,100,50,0", "H6,2026-01-10,Z,Gamma,10,100,50,1", "H7,2026-01-11,Z,Gamma,10,100,50,1"]) + "\n")
(ROOT / "synthetic_constraint_violations.csv").write_text((ROOT / "synthetic_handcalc.csv").read_text() + "\n".join([
 "B1,2026-01-12,X,Alpha,-1,100,80,0", "B2,2026-01-12,X,Alpha,5,100,80,2", "B3,2026-01-12,Y,,5,100,60,0", "B4,2026-01-12,Y,Beta,5,abc,60,0"]) + "\n")
(ROOT / "synthetic_empty_header_only.csv").write_text(HDR + "\n")
# ---- T01 normal input vs independent pandas calculation
df = pd.read_csv(ROOT / "retail-sales-clean.csv"); k = df[df.returned == 0]
ns, cg = (k.quantity * k.unit_price).sum(), (k.quantity * k.unit_cost).sum()
mg = lambda col: {c: ((g.quantity * (g.unit_price - g.unit_cost)).sum() / (g.quantity * g.unit_price).sum()) for c, g in k.groupby(col)}
lowc = sorted(mg("category"), key=mg("category").get)[:2]; lowr = sorted(mg("region"), key=mg("region").get)[:2]
rr = df.groupby("category").returned.mean(); hir = list(rr.sort_values(ascending=False).index[:2])
e_price = 0.01 * (k[k.category.isin(lowc)].quantity * k[k.category.isin(lowc)].unit_price).sum()
e_cost = 0.02 * (k[k.region.isin(lowr)].quantity * k[k.region.isin(lowr)].unit_cost).sum()
rt = df[(df.returned == 1) & df.category.isin(hir)]; e_ret = (rt.quantity * (rt.unit_price - rt.unit_cost)).sum() / 3
exp = sorted([("returns", e_ret), ("cost", e_cost), ("price", e_price)], key=lambda t: -t[1])
r, rec = run(ROOT / "retail-sales-clean.csv")
kind = lambda a: "returns" if a.startswith("Cut returns") else ("cost" if a.startswith("Negotiate") else "price")
got = [(kind(x["action"]), float(x["extra_gross_profit"])) for x in rec]
ok = r.returncode == 0 and [g[0] for g in got] == [e[0] for e in exp] and all(close(g[1], e[1]) for g, e in zip(got, exp))
log("T01", "Normal input", "Ranking and extra gross profit equal an independent pandas calculation: " + "; ".join(f"{a} {b:,.2f}" for a, b in exp),
    "; ".join(f"{a} {b:,.2f}" for a, b in got) + f"; ranks {[x['rank'] for x in rec]}; exit {r.returncode}", ok, "recommendations.csv, test_output.txt")
# ---- T02 missing / empty input
zero = Path(tempfile.mkdtemp()) / "zero.csv"; zero.write_text("")
r1, _ = run(ROOT / "does-not-exist.csv"); r2, _ = run(zero); r3, rec3 = run(ROOT / "synthetic_empty_header_only.csv")
ok = all(x.returncode != 0 for x in (r1, r2, r3)) and "not found" in r1.stderr and "no valid rows" in r2.stderr and "no valid rows" in r3.stderr and not rec3
log("T02", "Missing or empty input", "Missing file, zero-byte file and header-only file each stop with a clear error and write no recommendations",
    f"Missing: exit {r1.returncode}, '{r1.stderr.strip()}'; zero-byte: exit {r2.returncode}, '{r2.stderr.strip()}'; header-only: exit {r3.returncode}, '{r3.stderr.strip()}', output written={bool(rec3)}", ok,
    "synthetic_empty_header_only.csv (SYNTHETIC), test_output.txt")
# ---- T03 constraint violation: invalid rows ignored, results unchanged
r4, rec4 = run(ROOT / "synthetic_constraint_violations.csv"); r5, rec5 = run(ROOT / "synthetic_handcalc.csv")
same = [(x["action"], x["extra_gross_profit"]) for x in rec4] == [(x["action"], x["extra_gross_profit"]) for x in rec5]
log("T03", "Constraint violation", "4 invalid rows (quantity -1, returned flag 2, blank category, non-numeric price) are ignored, so the results equal those of the clean hand-calculated file",
    f"Results identical to the clean file: {same}; top action '{rec4[0]['action'] if rec4 else None}'", r4.returncode == 0 and same and len(rec4) == 3, "synthetic_constraint_violations.csv (SYNTHETIC), test_output.txt")
# ---- T04 hand-calculated example
want = [("returns", "400.00", "0.3800"), ("cost", "40.00", "0.3850"), ("price", "30.00", "0.3797")]
have = [(kind(x["action"]), x["extra_gross_profit"], x["new_gross_margin"]) for x in rec5]
log("T04", "Hand-calculated example", "Baseline 4,000 net sales, 1,500 profit (37.5%). Returns +400.00 (margin 38.00%), costs +40.00 (38.50%), price +30.00 (37.97%, because net sales also rise to 4,030); volume-loss note shows 9",
    "; ".join(f"{a} +{b} ({float(c)*100:.2f}%)" for a, b, c in have) + f"; price note: '{rec5[-1]['assumption']}'", have == want and rec5[-1]["assumption"].endswith("9"), "synthetic_handcalc.csv (SYNTHETIC), working shown in README, test_output.txt")
# ---- T05 reconciliation to Task 2
t2 = {x["metric"]: x["value"] for x in csv.DictReader(open(ROOT / "kpi_summary.csv"))}
out = subprocess.run([sys.executable, str(ROOT / "recommendations.py"), str(ROOT / "retail-sales-clean.csv")], cwd=tempfile.mkdtemp(), capture_output=True, text=True).stdout
import re; m = re.search(r"net sales ([\d,\.]+), gross profit ([\d,\.]+), margin ([\d\.]+)%, return rate ([\d\.]+)%", out)
tot = sum(float(x["extra_gross_profit"]) for x in rec)
ok = m and close(m[1].replace(",", ""), t2["net_sales"]) and close(m[2].replace(",", ""), t2["gross_profit"]) and close(m[3], float(t2["gross_margin_pct"]) * 100, 0.051) and close(m[4], float(t2["return_rate"]) * 100, 0.051) and close(tot, 12726.64)
log("T05", "Reconciliation to Task 2", "Baseline equals Task 2: net sales 699,180.00, gross profit 244,662.88, margin 35.0%, return rate 8.1%; the three gains add to 12,726.64",
    f"Baseline net sales {m[1]}, gross profit {m[2]}, margin {m[3]}%, return rate {m[4]}%; gains add to {tot:,.2f}", bool(ok), "kpi_summary.csv (Task 2 reference), recommendations.csv")
# ---- T06 deliverables quote the same numbers
txt = {n: subprocess.run(["pdftotext", str(ROOT / n), "-"], capture_output=True, text=True).stdout for n in ("decision-memo.pdf", "presentation.pdf")}
figs = [f"+{float(x['extra_gross_profit']):,.0f}" for x in rec] + [f"{float(x['new_gross_margin'])*100:.2f}%" for x in rec]
miss = {n: [f for f in figs if f not in t] for n, t in txt.items()}
log("T06", "Memo and presentation match the analysis", f"Every impact and margin in recommendations.csv ({', '.join(figs)}) appears in decision-memo.pdf and presentation.pdf",
    f"Missing from memo: {miss['decision-memo.pdf'] or 'none'}; missing from presentation: {miss['presentation.pdf'] or 'none'}", not any(miss.values()), "decision-memo.pdf, presentation.pdf")
with open(ROOT / "validation-log.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"]); w.writerows(results)
bad = [x[0] for x in results if x[4] != "PASS"]; print("SUMMARY:", f"{len(results)-len(bad)}/{len(results)} passed", f"FAILED: {bad}" if bad else ""); sys.exit(1 if bad else 0)
