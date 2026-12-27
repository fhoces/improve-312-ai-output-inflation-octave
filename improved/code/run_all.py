#!/usr/bin/env python3
"""Study 312: run the authors' model (unchanged) in GNU Octave with three stand-ins, and compare.

Usage: python3 code/run_all.py <inputs folder> [--out <out folder>] [--with-b] [--skip-run]
The inputs folder holds AI_output_inflation/DSGE_Model/ as unzipped from the authors' deposit
(Mendeley Data, DOI 10.17632/rfxjznyt3h.1). Octave is called as `conda run -n octave octave-cli`
unless the variable OCTAVE_CMD gives another command.
"""
import argparse
import csv
import math
import os
import re
import shlex
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))

NEEDED = [
    "DSGE_Model/Simulation/US_AI_Simulation_main.m",
    "DSGE_Model/Simulation/US_AI_Simulation_Robustness.m",
    "DSGE_Model/Simulation/steady_state_results.mat",
    "DSGE_Model/Data/naics2_TFP.csv",
    "DSGE_Model/Data/US_io_results.mat",
    "DSGE_Model/Data/US_employment_results.mat",
    "DSGE_Model/Graphs/Figure_5a.eps",
    "DSGE_Model/Graphs/Table_5.csv",
    "DSGE_Model/Graphs/Table_7.csv",
]

# Figure 5a axes, read from the grid lines of the authors' EPS (see log/frozen.txt)
X0, DX = 73.0, 4.5          # x = 73 + 4.5 * quarter
Y_ZERO, Y_PER_PCT = 278.7, (440.5 - 36.0) / 25.0
COLOURS = {"unanticipated": "0 0.6 0.6", "anticipated": "1 0.6 0.2"}


def octave_cmd():
    c = os.environ.get("OCTAVE_CMD")
    return shlex.split(c) if c else ["conda", "run", "-n", "octave", "octave-cli"]


def read_eps_line(path, colour):
    """Return {quarter: percent} for the stroked path drawn in the given RGB colour."""
    lines = open(path, encoding="latin-1").read().splitlines()
    out = {}
    for i, ln in enumerate(lines):
        if ln.strip() == colour + " RC":
            j = i + 1
            pts = []
            while j < len(lines) and lines[j].strip() != "S":
                m = re.match(r"^\s*([-\d.]+)\s+([-\d.]+)\s+[ML]$", lines[j])
                if m:
                    pts.append((float(m.group(1)), float(m.group(2))))
                j += 1
            if len(pts) > 30:  # the data line, not the legend sample
                for x, y in pts:
                    qf = (x - X0) / DX
                    q = round(qf)
                    if abs(qf - q) < 1e-3 and 1 <= q <= 60:
                        out[q] = (Y_ZERO - y) / Y_PER_PCT
                return out
    raise SystemExit("STOP: no line of colour %s in %s" % (colour, path))


def read_csv_dict(path, key, val):
    with open(path) as f:
        return {r[key]: float(r[val]) for r in csv.DictReader(f)}


def run_octave(script, args, logpath):
    cmd = octave_cmd() + ["--norc", os.path.join(HERE, script)] + args
    which = " ".join(args[2:])
    t0 = time.time()
    with open(logpath, "w") as log:
        p = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT)
    print("octave %s: exit %d after %.0f s (log %s)" % (which, p.returncode, time.time() - t0, os.path.basename(logpath)))
    return p.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("--out", default=os.path.join(HERE, "..", "out"))
    ap.add_argument("--with-b", action="store_true", help="also run check B (the 1.5 percent scenario, about 35 minutes)")
    ap.add_argument("--with-t1", action="store_true", help="also run test T1 (no AI shock, about 35 minutes)")
    ap.add_argument("--skip-run", action="store_true", help="only compare files already in the out folder")
    a = ap.parse_args()

    src = os.path.join(os.path.abspath(a.inputs), "AI_output_inflation")
    missing = [n for n in NEEDED if not os.path.exists(os.path.join(src, n))]
    if missing:
        raise SystemExit("STOP: missing inputs: " + ", ".join(missing))
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    work = os.path.join(out, "work", "DSGE_Model")

    if not a.skip_run:
        if os.path.exists(os.path.dirname(work)):
            shutil.rmtree(os.path.dirname(work))
        shutil.copytree(os.path.join(src, "DSGE_Model"), work)
        rc = run_octave("driver.m", [work, out, "main",
                        os.path.join(src, "DSGE_Model", "Simulation", "steady_state_results.mat")],
                        os.path.join(out, "octave_main.log"))
        if not os.path.exists(os.path.join(out, "fig5a_main.csv")):
            raise SystemExit("STOP: the main run wrote no results (exit %d)" % rc)
        if a.with_b:
            run_octave("driver_b.m", [work, out, "3", "large"], os.path.join(out, "octave_b.log"))
        if a.with_t1:
            run_octave("driver_b.m", [work, out, "0", "zero"], os.path.join(out, "octave_t1.log"))

    G = os.path.join(src, "DSGE_Model", "Graphs")
    eps_un = read_eps_line(os.path.join(G, "Figure_5a.eps"), COLOURS["unanticipated"])
    eps_an = read_eps_line(os.path.join(G, "Figure_5a.eps"), COLOURS["anticipated"])
    t5 = {r["Variable"]: r for r in csv.DictReader(open(os.path.join(G, "Table_5.csv")))}
    t7 = {r["Variable"]: r for r in csv.DictReader(open(os.path.join(G, "Table_7.csv")))}

    ours = {}
    with open(os.path.join(out, "fig5a_main.csv")) as f:
        for r in csv.DictReader(f):
            ours[int(r["quarter"])] = r
    sc = read_csv_dict(os.path.join(out, "main_scalars.csv"), "name", "value")

    checks = []

    def add(name, ours_v, target, ok, note=""):
        checks.append((name, ours_v, target, "passed" if ok else "failed", note))

    def rel(a_, b_):
        return abs(a_ - b_) / abs(b_)

    # A: unanticipated line, Figure 5a
    un = {q: float(ours[q]["unanticipated_gdp_pct"]) for q in range(1, 61)}
    an = {q: float(ours[q]["anticipated_gdp_pct"]) for q in range(1, 61)}
    for q in (40, 60):
        add("A Figure 5a unanticipated GDP, quarter %d (year %d), percent" % (q, q // 4), un[q], eps_un[q],
            rel(un[q], eps_un[q]) <= 0.04)
    mx = max(abs(un[q] - eps_un[q]) for q in range(1, 61))
    add("A Figure 5a unanticipated GDP, largest gap over quarters 1 to 60, percentage points", mx, 0.05, mx <= 0.05,
        "rule: at most 0.05")
    # A2, A3
    fss = float(t5["GDP"]["Final_steady_state"])
    add("A2 long-run GDP (final steady state), percent", sc["final_ss_gdp_pct"], fss,
        rel(sc["final_ss_gdp_pct"], fss) <= 0.04 and round(sc["final_ss_gdp_pct"], 1) == round(fss, 1))
    umax = float(t5["GDP"]["Unanticipated_max"])
    add("A3 unanticipated maximum of GDP over 200 quarters, log points times 100", sc["unanticipated_max_y_va"], umax,
        rel(sc["unanticipated_max_y_va"], umax) <= 0.04)
    # A4: calibration against the authors' shipped steady_state_results.mat
    ss_note = os.path.join(out, "ss_params_compare.txt")
    if os.path.exists(ss_note):
        d = read_csv_dict(ss_note, "name", "value")
        add("A4 calibration (steady_state_results.mat), largest relative gap", d["max_rel_gap"], 1e-4,
            d["max_rel_gap"] < 1e-4, "%d parameters" % int(d["n"]))
    # A5: anticipated line
    mxa = max(abs(an[q] - eps_an[q]) for q in range(1, 61))
    add("A5 Figure 5a anticipated GDP, quarter 40, percent", an[40], eps_an[40], rel(an[40], eps_an[40]) <= 0.04)
    add("A5 Figure 5a anticipated GDP, largest gap over quarters 1 to 60, percentage points", mxa, 0.05, mxa <= 0.05)
    # T2: must fail
    mxt = max(abs(an[q] - eps_un[q]) for q in range(1, 61))
    add("T2 (must fail) anticipated path against the unanticipated line, largest gap", mxt, 0.05, mxt <= 0.05,
        "a pass here would be a fault")

    # B: the 2024 printed numbers against the authors' own 1.5 percent run
    bfile = os.path.join(out, "large_unanticipated.csv")
    if os.path.exists(bfile):
        lg = {}
        with open(bfile) as f:
            for r in csv.DictReader(f):
                lg[int(r["quarter"])] = float(r["gdp_pct"])
        rs = read_csv_dict(os.path.join(out, "large_scalars.csv"), "name", "value")
        add("B 2024 text 'almost 30' at year 10 against the 1.5 percent run, quarter 40", lg[40], 30.0,
            27.0 <= lg[40] <= 30.0, "rule: between 27 and 30")
        add("B 2024 text 'around 35' in the long run against the 1.5 percent run", rs["long_run_gdp_pct"], 35.0,
            rel(rs["long_run_gdp_pct"], 35.0) <= 0.04)
        t7v = float(t7["Long-run GDP (%)"]["High_AI_effectiveness"])
        add("B2 long-run GDP of the 1.5 percent run against the authors' Table 7", rs["long_run_gdp_pct"], t7v,
            rel(rs["long_run_gdp_pct"], t7v) <= 0.04)
        add("B (diagnostic) 1.5 percent run at quarter 60 (year 15), against about 31 read by eye in 2024",
            lg[60], 31.0, rel(lg[60], 31.0) <= 0.04, "read by eye, diagnostic only")

    tfile = os.path.join(out, "zero_unanticipated.csv")
    if os.path.exists(tfile):
        with open(tfile) as f:
            z = max(abs(float(r["gdp_pct"])) for r in csv.DictReader(f))
        add("T1 no AI shock: largest absolute GDP gap over 200 quarters, percent", z, 1e-6, z < 1e-6,
            "must hold; the check of A against 7.38 then fails")

    with open(os.path.join(out, "checks.txt"), "w") as f:
        f.write("check | ours | target | result | note\n")
        for c in checks:
            f.write("%s | %.6f | %.6f | %s | %s\n" % c)
    with open(os.path.join(out, "fig5a_compare.csv"), "w") as f:
        f.write("quarter,ours_unanticipated,authors_eps_unanticipated,ours_anticipated,authors_eps_anticipated\n")
        for q in range(1, 61):
            f.write("%d,%.6f,%.6f,%.6f,%.6f\n" % (q, un[q], eps_un[q], an[q], eps_an[q]))
    for c in checks:
        print("%s: ours %.6f, target %.6f, %s" % (c[0], c[1], c[2], c[3]))


if __name__ == "__main__":
    main()
