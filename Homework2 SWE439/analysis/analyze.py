"""Compute the JESR usability metrics and draw the figures.

Usage:  python analyze.py [DATA_DIR] [OUT_DIR]          defaults: ../data  ../results

Inputs  DATA_DIR/sessions.csv        (falls back to sessions_template.csv, where the team entered the data)
        DATA_DIR/response_times.csv  (falls back to response_times_template.csv)
Outputs OUT_DIR/metrics.json, OUT_DIR/tables.md, OUT_DIR/figures/*.png

Data situation (see report Section 2.4): each task was performed once by one experienced team member,
and each response time was taken once. Everything is computed directly from those rows.
No participant rows are invented.
"""
import csv
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "data"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / "results"
FIG = OUT / "figures"
FIG.mkdir(parents=True, exist_ok=True)

TASK_NAMES = {"T1": "Check transit time", "T3": "Wallet top-up (50 SAR)", "T4": "Buy toll ticket",
              "T5": "Buy car insurance", "T6": "Find assistance"}
EXTRA_TAP_CAUSE = {"T3": "changing the pre-filled amount", "T4": "registering a vehicle",
                   "T5": "registering a vehicle + driver data"}
C = {"meas": "#2a6f97", "opt": "#9cc5e0", "nov": "#e07a5f", "extra": "#e07a5f",
     "ok": "#3a9d5d", "warn": "#d9a400", "bad": "#c0392b"}


def read_csv(name):
    """Prefer NAME.csv, fall back to NAME_template.csv. Excel on Windows saves cp1252, others UTF-8."""
    for f in (DATA / f"{name}.csv", DATA / f"{name}_template.csv"):
        if f.exists():
            raw = f.read_bytes()
            try:
                text = raw.decode("utf-8-sig")
            except UnicodeDecodeError:
                text = raw.decode("cp1252")
            return list(csv.DictReader(text.splitlines())), f.name
    sys.exit(f"no {name}.csv in {DATA}")


def num(x):
    x = (x or "").strip()
    return float(x) if x else None


def nice_device(d):
    """'iphone 15 pro' -> 'iPhone 15 Pro'."""
    words = d.strip().split()
    return " ".join("iPhone" if w.lower() == "iphone" else w.capitalize() if w.isalpha() else w for w in words)


def lostness(n, s, r):
    """Smith (1996): L = sqrt((N/S - 1)^2 + (R/N - 1)^2)."""
    if not (n and s and r):
        return None
    return math.sqrt((n / s - 1) ** 2 + (r / n - 1) ** 2)


# ----------------------------------------------------------------------------- measured task data
raw_sessions, sessions_file = read_csv("sessions")
tasks = []
for r in raw_sessions:
    if num(r.get("time_s")) is None:          # e.g. the dropped T2 row
        continue
    taps, opt = num(r["taps"]) or 0, num(r["optimal_taps"]) or 0
    S, N, R = num(r["screens_total"]), num(r["screens_distinct"]), num(r["screens_optimal"])
    assists = int(num(r.get("assists")) or 0)
    tasks.append({
        "task": r["task"].strip(), "name": TASK_NAMES.get(r["task"].strip(), r["task"].strip()),
        "participant": r["participant"].strip(), "device": nice_device(r["device"]),
        "novice": r["novice"].strip().lower() in ("yes", "y", "1"),
        "time_s": num(r["time_s"]), "success": int(num(r["success"]) or 0) if assists == 0 else 0,
        "errors": int(num(r["errors"]) or 0), "assists": assists,
        "taps": taps, "optimal_taps": opt, "extra_taps": taps - opt,
        "tap_efficiency": (opt / taps) if taps else 1.0,   # 0 taps needed and 0 used = 100%
        "screens_total": S, "screens_distinct": N, "screens_optimal": R,
        "lostness": lostness(N, S, R),
        "path": (r.get("screen_path") or "").strip(),
        "notes": " ".join(x.strip() for x in (r.get("error_notes"), r.get("Note"), r.get("note")) if x and x.strip()),
    })
tasks.sort(key=lambda t: t["task"])

for t in tasks:
    t["extra_cause"] = EXTRA_TAP_CAUSE.get(t["task"], "") if t["extra_taps"] > 0 else ""

n = len(tasks)
lost = [t["lostness"] for t in tasks if t["lostness"] is not None]
overall = {
    "sessions_file": sessions_file, "tasks": n, "participants": sorted({t["participant"] for t in tasks}),
    "devices": sorted({t["device"] for t in tasks}),
    "success_rate": sum(t["success"] for t in tasks) / n, "errors_total": sum(t["errors"] for t in tasks),
    "assists_total": sum(t["assists"] for t in tasks),
    "taps_total": sum(t["taps"] for t in tasks), "optimal_taps_total": sum(t["optimal_taps"] for t in tasks),
    "tap_efficiency_overall": sum(t["optimal_taps"] for t in tasks) / sum(t["taps"] for t in tasks),
    "time_total": sum(t["time_s"] for t in tasks),
    # ISO/IEC 25022 time-based efficiency: mean(success / time), goals per minute
    "time_based_eff_per_min": sum(t["success"] / t["time_s"] * 60 for t in tasks) / n,
    "lostness_mean": sum(lost) / len(lost) if lost else None,
}

# ----------------------------------------------------------------------------- response times
raw_rt, rt_file = read_csv("response_times")
response = []
for r in raw_rt:
    s = num(r.get("seconds"))
    if not s:                                  # live_broadcast row = 0 / feature not available
        continue
    response.append({"measure": r["measure"].strip(), "seconds": s, "device": nice_device(r["device"]),
                     "network": r["network"].strip(), "notes": (r.get("notes") or "").strip()})
overall["response_file"] = rt_file


def verdict(m, s):
    if m == "cold_launch":
        return "excessive (≥ 5 s)" if s >= 5 else "acceptable (< 5 s)"
    return "instant (≤ 0.1 s)" if s <= 0.1 else "flow kept (≤ 1 s)" if s <= 1 else "noticeable delay (> 1 s)"


for r in response:
    r["verdict"] = verdict(r["measure"], r["seconds"])


# ----------------------------------------------------------------------------- figures
def save(fig, name):
    fig.tight_layout(); fig.savefig(FIG / name, dpi=200); plt.close(fig)


labels = [f"{t['task']}\n{t['name']}" for t in tasks]
x = list(range(n))

# 1  taps: optimal part + extra part
fig, ax = plt.subplots(figsize=(8, 4.2))
opt = [t["optimal_taps"] for t in tasks]; extra = [t["extra_taps"] for t in tasks]
ax.bar(x, opt, color=C["meas"], label="Taps on the optimal path")
ax.bar(x, extra, bottom=opt, color=C["extra"], label="Extra taps")
for i, t in enumerate(tasks):
    ax.text(i, t["taps"] + 0.5, f"{int(t['taps'])} taps\n{t['tap_efficiency']:.0%} eff.", ha="center", fontsize=8)
    if t["extra_cause"]:
        ax.text(i, opt[i] + extra[i] / 2, t["extra_cause"].replace(" + ", "\n+ ").replace("registering ", "registering\n")
                .replace("the pre-filled", "the\npre-filled"), ha="center", va="center", fontsize=6.5, color="white")
ax.set_xticks(x, labels, fontsize=8); ax.set_ylabel("Taps"); ax.set_ylim(0, max(t["taps"] for t in tasks) * 1.25 + 1)
ax.set_title("Taps used per task (measured): optimal vs. extra"); ax.legend(fontsize=8, loc="upper left")
save(fig, "fig_taps.png")

# 2  time on task (measured)
fig, ax = plt.subplots(figsize=(8, 4.2))
vals = [t["time_s"] for t in tasks]
ax.bar(x, vals, 0.55, color=C["meas"], label="Measured (experienced member)")
for i, v in enumerate(vals):
    ax.text(i, v + 0.3, f"{v:.1f} s", ha="center", fontsize=8)
ax.set_xticks(x, labels, fontsize=8); ax.set_ylabel("Seconds"); ax.set_ylim(0, max(vals) * 1.15 + 1)
ax.set_title("Time on task per task (measured)"); ax.legend(fontsize=8)
save(fig, "fig_time_on_task.png")

# 3  response times
if response:
    fig, ax = plt.subplots(figsize=(8, 3.6))
    names = [f"{r['measure']}\n({r['device']})" for r in response]
    vals = [r["seconds"] for r in response]
    cols = [C["bad"] if (r["measure"] == "cold_launch" and r["seconds"] >= 5) or r["seconds"] > 1 else C["ok"]
            for r in response]
    ax.barh(names, vals, color=cols)
    for i, v in enumerate(vals):
        ax.text(v + 0.08, i, f"{v:.1f} s", va="center", fontsize=8)
    ax.axvline(1, ls=":", color="#555", lw=1, label="1 s: user's flow of thought kept (Nielsen)")
    ax.axvline(5, ls="--", color=C["bad"], lw=1, label="5 s: excessive cold start (Android vitals)")
    ax.set_xlim(0, max(7, max(vals) + 1)); ax.set_xlabel("Seconds (measured, one reading each)")
    ax.set_title("System response times"); ax.legend(fontsize=7, loc="lower right"); ax.invert_yaxis()
    ax.tick_params(axis="y", labelsize=8)
    save(fig, "fig_response_times.png")


# ----------------------------------------------------------------------------- tables
def f(v, d=1):
    return "–" if v is None else f"{v:.{d}f}"


o = overall
L = ["# JESR usability metrics (analyze.py)\n",
     f"Source: data/{sessions_file}, data/{rt_file}. One attempt per task by one experienced team member.\n",
     "## Measured per task\n",
     "| Task | Who / device | Success | Time (s) | Errors | Assists | Taps (opt.) | Tap eff. | Screens S/N/R | Lostness |",
     "|---|---|---|---|---|---|---|---|---|---|"]
for t in tasks:
    L.append(f"| {t['task']} {t['name']} | {t['participant']} / {t['device']} | {t['success']} | {f(t['time_s'])} | "
             f"{t['errors']} | {t['assists']} | {int(t['taps'])} ({int(t['optimal_taps'])}) | {t['tap_efficiency']:.0%} | "
             f"{f(t['screens_total'], 0)}/{f(t['screens_distinct'], 0)}/{f(t['screens_optimal'], 0)} | {f(t['lostness'], 2)} |")
L += ["", f"Overall: success {o['success_rate']:.0%} ({n}/{n}), errors {o['errors_total']}, assists {o['assists_total']}, "
      f"taps {int(o['taps_total'])} vs {int(o['optimal_taps_total'])} optimal (tap efficiency {o['tap_efficiency_overall']:.0%}), "
      f"mean lostness {f(o['lostness_mean'], 2)}, time-based efficiency {o['time_based_eff_per_min']:.1f} goals/min\n",
      "## Extra taps per task\n",
      "| Task | Taps | Optimal taps | Extra taps | Cause |", "|---|---|---|---|---|"]
for t in tasks:
    L.append(f"| {t['task']} | {int(t['taps'])} | {int(t['optimal_taps'])} | {int(t['extra_taps'])} | {t['extra_cause'] or '–'} |")
L += ["", "## Response times (measured, one reading each)\n",
      "| Measure | Seconds | Device | Network | Verdict | Notes |", "|---|---|---|---|---|---|"]
for r in response:
    L.append(f"| {r['measure']} | {r['seconds']:.1f} | {r['device']} | {r['network']} | {r['verdict']} | {r['notes']} |")
(OUT / "tables.md").write_text("\n".join(L) + "\n", encoding="utf-8")
(OUT / "metrics.json").write_text(json.dumps({"tasks": tasks, "overall": overall, "response": response}, indent=2),
                                  encoding="utf-8")
print("\n".join(L))
print(f"\nFigures written to {FIG}")
