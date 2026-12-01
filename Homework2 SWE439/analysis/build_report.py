"""Build SWE439_HW2_Report.docx (and .pdf via MS Word, if available).

Usage: python build_report.py            (run analyze.py first)

Reads  ../results/metrics.json, ../results/figures/*.png
       ../screenshots/captions.csv  (file,caption,section   section = findings | analysis)
       narrative.md                 (team-written text: Findings commentary / Analysis / Recommendations / Conclusion)
Sections whose data or text is still missing are printed as a red  [PENDING ...]  note.
"""
import csv
import datetime as dt
import json
import math
import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RES, FIG, SHOTS = ROOT / "results", ROOT / "results" / "figures", ROOT / "screenshots"
OUT_DOCX = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else ROOT / "SWE439_HW2_Report.docx"

TEAM = ["Abdelrahman Osman – 202253120", "Mohammed Alroomi – 202250760",
        "Mohammed Alabdullatif – 202346910", "Ayman Musalli – 202270440"]

metrics = json.loads((RES / "metrics.json").read_text(encoding="utf-8")) if (RES / "metrics.json").exists() else None
narr_file = HERE / "narrative.md"
narrative = {}
if narr_file.exists():
    cur = None
    for line in narr_file.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^##\s+(.*)", line)
        if m:
            cur = m.group(1).strip().lower(); narrative[cur] = []
        elif cur is not None:
            narrative[cur].append(line)

# ----------------------------------------------------------------------------- helpers
doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2)
fig_no = [0]; tab_no = [0]


def para(text="", bold=False, size=None, align=None, italic=False, color=None, space_after=6):
    p = doc.add_paragraph()
    _runs(p, text, bold, italic, size, color)
    if align == "c": p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(space_after)
    return p


def _runs(p, text, bold=False, italic=False, size=None, color=None):
    # **bold** inline support
    for i, chunk in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        if not chunk: continue
        r = p.add_run(chunk); r.bold = bold or i % 2 == 1; r.italic = italic
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = RGBColor.from_string(color)


def bullet(text):
    p = doc.add_paragraph(style="List Bullet"); _runs(p, text); p.paragraph_format.space_after = Pt(2)


def pending(what):
    para(f"[PENDING – {what}]", bold=True, color="C0392B")


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcolor); tcPr.append(sh)


def table(header, rows, caption, widths=None, size=9):
    tab_no[0] += 1
    c = para(f"Table {tab_no[0]}: {caption}", bold=True, size=9, space_after=2)
    c.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(header)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        cell = t.rows[0].cells[i]; cell.text = ""; _runs(cell.paragraphs[0], h, bold=True, size=size); shade(cell, "D9E7F2")
    for r in rows:
        cells = t.add_row().cells
        for i, v in enumerate(r):
            cells[i].text = ""; _runs(cells[i].paragraphs[0], str(v), size=size)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths): row.cells[i].width = Cm(w)
    para("", space_after=4)


def figure(path, caption, width=15.5):
    if not Path(path).exists():
        pending(f"figure {Path(path).name}"); return
    fig_no[0] += 1
    doc.add_picture(str(path), width=Cm(width)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[-1].paragraph_format.keep_with_next = True
    para(f"Figure {fig_no[0]}: {caption}", italic=True, size=9, align="c")


def render_md(lines):
    """Tiny markdown renderer: paragraphs, '- ' bullets, '### ' sub-headings, ![caption](file) images."""
    buf = []
    def flush():
        if buf: para(" ".join(buf)); buf.clear()
    for line in lines:
        s = line.strip()
        img = re.match(r"!\[(.*?)\]\((.*?)\)", s)
        if not s: flush()
        elif s.startswith("### "): flush(); doc.add_heading(s[4:], level=3)
        elif s.startswith("- "): flush(); bullet(s[2:])
        elif img:
            flush(); p = Path(img.group(2))
            figure(p if p.is_absolute() else ROOT / p, img.group(1), width=7 if "screenshots" in str(p) else 15.5)
        else: buf.append(s)
    flush()


def narrative_section(key, what):
    if narrative.get(key) and any(l.strip() for l in narrative[key]): render_md(narrative[key])
    else: pending(what)


def screenshots(section):
    """Place the section's screenshots side by side in one borderless table row, each with its figure caption."""
    f = SHOTS / "captions.csv"
    if not f.exists(): return 0
    with open(f, newline="", encoding="utf-8-sig") as fh:
        items = [r for r in csv.DictReader(fh) if r.get("file") and (SHOTS / r["file"]).exists()
                 and (r.get("section") or "findings").strip().lower() == section]
    if not items: return 0
    t = doc.add_table(rows=1, cols=len(items)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    width = min(5.0, 16.0 / len(items) - 0.4)
    for cell, r in zip(t.rows[0].cells, items):
        fig_no[0] += 1
        p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(SHOTS / r["file"]), width=Cm(width))
        c = cell.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _runs(c, f"Figure {fig_no[0]}: {r['caption']}", italic=True, size=8)
    para("", space_after=4)
    return len(items)


def fmt(v, d=1, pct=False):
    if v is None or (isinstance(v, float) and math.isnan(v)): return "–"
    return f"{v * 100:.{d}f}%" if pct else f"{v:.{d}f}"


# ----------------------------------------------------------------------------- title page
para("King Fahd University of Petroleum & Minerals · Information and Computer Science Department", align="c", size=10)
para("SWE 439: Software Quality Engineering (Term 261)", align="c", size=10)
para("Homework 2", bold=True, align="c", size=14)
para("Measuring the Usability of the JESR App with Objective Usability Metrics", bold=True, align="c", size=16)
para("Team 10", bold=True, align="c")
for m in TEAM: para(m, align="c", space_after=0)
para(f"Submitted: {dt.date.today():%d %B %Y}", align="c")

# ----------------------------------------------------------------------------- 1 introduction
doc.add_heading("1. Introduction", level=1)
para("JESR (جسر) is the official mobile app of the King Fahd Causeway Authority (KFCA), the authority that runs the "
     "25 km causeway between Saudi Arabia and Bahrain. More than 33 million passengers crossed it in 2024 [10]. The app shows the "
     "expected transit time across the causeway. It also handles the causeway's paid services: an e-wallet, prepaid "
     "toll tickets (needed for the non-stop E-JESR lane), causeway car insurance and the JESR Plus reservations [11][12].")
para("Many travellers use these services in a car queue at the border, often on mobile data and under time pressure. "
     "A slow screen, a hidden menu or a failed payment step directly costs them time, and it pushes them back to the "
     "cash lanes the app was built to empty. KFCA reports that app prepayment cut gate crossing time from about 15 s to "
     "3 s [12]. That gain only holds if travellers can actually complete the app tasks. "
     "Usability is therefore a key external quality attribute of this app. In ISO 9241-11 it is the extent to which "
     "specified users achieve specified goals with effectiveness, efficiency and satisfaction in a specified context of use [1].")
para("The purpose of this homework is to (i) find objective, data-driven usability metrics, without surveys; "
     "(ii) define each metric, explain why it matters and show how to measure it; (iii) select at least three metrics; "
     "and (iv) use them to evaluate JESR, analyse the results and recommend improvements.")

# ----------------------------------------------------------------------------- 2 methodology
doc.add_heading("2. Methodology", level=1)
doc.add_heading("2.1 Process", level=2)
for b in [
    "**Metric search.** We reviewed usability measurement standards (ISO 9241-11 [1], ISO/IEC 25010 and 25022 [2][3]) and "
    "the measurement literature (Tullis & Albert [4], Sauro & Lewis [5], Nielsen [6][7], Smith [8]). "
    "We kept only metrics that are computed from observed behaviour or system logs. Questionnaires such as SUS, SEQ and "
    "NPS were excluded because the guidelines require metrics that do not rely on surveys.",
    "**Metric catalogue.** For each of 12 metrics we wrote a definition, its importance and how to measure it (Table 1).",
    "**Selection.** Each metric was scored 1–3 on the three criteria the guidelines give: relevance to JESR's core functions, "
    "ease of measurement and impact on user experience. We selected the five metrics with the highest totals (Table 2).",
    "**Evaluation.** Team members performed five core tasks in the app on their own iPhones while the time, taps, screens and "
    "errors were recorded (protocol in protocol/usability-test-protocol.md), and system response times were measured separately. "
    "The analysis is done by "
    "analysis/analyze.py, so every number and graph in Sections 3–4 can be reproduced from data/.",
]: bullet(b)

doc.add_heading("2.2 Usability metrics catalogue", level=2)
catalogue = [
    ("M1 Task success (completion) rate", "Share of task attempts completed without help: successes / attempts.",
     "Main effectiveness measure (ISO 9241-11). A failed attempt means the user cannot use the service at all.",
     "Observe whether the user reaches the task's end screen within the time limit. Example: 4 of 5 users reach the toll payment screen = 80%."),
    ("M2 Time on task", "Time from the start of a task until it is completed, for successful attempts.",
     "Main efficiency measure. It matters most at the border queue, where every second spent in the app is waiting time.",
     "Stopwatch or screen-recording timestamps. Reported as a geometric mean because task times are skewed [5]. Example: 38 s to start a 50 SAR top-up."),
    ("M3 Error rate", "Number of errors (wrong taps, rejected inputs, dead ends) per task attempt; also the share of error-free attempts.",
     "Shows where the design misleads users. Errors in payment flows can cost money and trust.",
     "Observer codes each error from the recording using fixed rules. Example: 0.6 errors per attempt on 'buy toll ticket'."),
    ("M4 Navigation efficiency (taps vs. optimal, lostness)", "Tap efficiency = optimal taps / taps used. Lostness L = √((N/S−1)² + (R/N−1)²), where S = screens visited, N = distinct screens and R = minimum screens needed [8].",
     "Measures how easy it is to find a function in the menu structure. L > 0.4 means the user starts to be lost [8].",
     "Count taps and the screen path from the recording; count the optimal path once with an expert. Example: 9 taps vs. 5 optimal = 56%."),
    ("M5 System response time", "Time between a user action and the usable result: cold/warm launch, login and screen loads.",
     "Response times above 1 s break the user's flow of thought, and above 10 s users lose attention [7]. Android vitals treats a cold start of 5 s or more as excessive [9].",
     "Frame-by-frame reading of a screen recording, repeated 5 times. Example: cold launch 4.2 s."),
    ("M6 Learnability (time reduction)", "Change in time on task between the first and a repeated attempt of the same task.",
     "Most JESR users are repeat travellers, so the app should get faster with use.",
     "Repeat selected tasks (trial 2) and compare paired times. Example: −35% time on the second top-up."),
    ("M7 Time-based / relative efficiency", "ISO/IEC 25022 [3]: mean of (success / time) in goals per minute, and the share of total time spent on successful attempts.",
     "Combines effectiveness and efficiency in one number that can be compared across app versions.",
     "Computed from M1 and M2 data. Example: 1.9 goals/min."),
    ("M8 Assistance / help requests", "Number of times a user needs help (asks the observer, opens help or calls support) per task.",
     "Shows tasks that users cannot complete on their own.",
     "Observer tally. Example: 2 of 5 users needed help to find insurance."),
    ("M9 Abandonment rate", "Share of started flows that users quit before the end, for example top-ups started but not paid.",
     "In payment flows, abandonment is a direct loss for both the user and KFCA.",
     "Funnel analytics (developer side) or test observation. Example: 30% leave on the vehicle-details step."),
    ("M10 Crash-free session rate", "Share of sessions without a crash or ANR (app not responding).",
     "A crash during payment or at the gate is the worst possible experience.",
     "Crashlytics / Android vitals / App Store crash reports (developer access needed); in a test, count crashes per session."),
    ("M11 Touch-target compliance", "Share of interactive elements at least 44×44 pt (Apple) or 48×48 dp (Android) [13][14].",
     "Small targets cause mis-taps, especially in a moving car queue.",
     "Measure element bounds from screenshots or the layout inspector. Example: 82% of buttons comply."),
    ("M12 Text contrast compliance", "Share of text elements meeting the WCAG 2.1 contrast ratio of 4.5:1 [15].",
     "Text must stay readable in bright sunlight at the border.",
     "Sample foreground and background colours from screenshots and compute the ratio. Example: grey hint text 2.9:1 fails."),
]
table(["Metric", "Definition", "Why it matters", "How it is measured (example)"],
      catalogue, "Catalogue of objective usability metrics", widths=[3.2, 4.3, 4.3, 4.8], size=8)

doc.add_heading("2.3 Metric selection", level=2)
para("Scores: 3 = high, 1 = low. Relevance = how directly the metric reflects JESR's core functions (traffic info, "
     "wallet, toll, insurance). Ease = whether it can be measured without developer access and without surveys. "
     "Impact = how much the metric affects the user experience.")
sel = [("M1 Task success rate", 3, 3, 3), ("M2 Time on task", 3, 3, 3), ("M3 Error rate", 3, 3, 3),
       ("M4 Navigation efficiency", 3, 2, 3), ("M5 Response time", 3, 3, 2), ("M6 Learnability", 2, 2, 2),
       ("M7 Time-based efficiency", 2, 3, 2), ("M8 Assistance requests", 2, 3, 2), ("M9 Abandonment", 3, 1, 3),
       ("M10 Crash-free sessions", 2, 1, 3), ("M11 Touch targets", 1, 2, 2), ("M12 Text contrast", 1, 2, 2)]
table(["Metric", "Relevance", "Ease", "Impact", "Total", "Selected"],
      [(m, r, e, i, r + e + i, "Yes" if r + e + i >= 8 else ("Derived" if m[:3] in ("M6 ", "M7 ", "M8 ") else "No"))
       for m, r, e, i in sel], "Selection scoring (selected: total ≥ 8; derived = computed from the same data at no extra cost)",
      widths=[5, 2, 2, 2, 2, 2.5])
para("M1–M3 are the core ISO 9241-11 measures of effectiveness and efficiency. M4 targets JESR's main structural "
     "risk: many services (wallet, toll, insurance, vehicles, assistance) behind one menu. M5 matters because the app "
     "is used on mobile data at the border. M9 and M10 have high impact but need KFCA's analytics, so we did not "
     "select them. M6–M8 are reported as well because they come from the same sessions at no extra cost.")

doc.add_heading("2.4 Test design", level=2)
tasks_tbl = [("T1", "Find the current expected transit time", "Transit time shown"),
             ("T3", "Check the wallet balance and start a 50 SAR top-up", "Payment method screen"),
             ("T4", "Buy a prepaid toll ticket (round-trip package) for your car", "Payment screen"),
             ("T5", "Buy causeway car insurance", "Payment screen"),
             ("T6", "Find KFCA's assistance / support", "Assistance screen shown")]
table(["ID", "Task", "Success = reaching"], tasks_tbl,
      "Core tasks (no payment was completed in any task). Task T2, watching the live camera broadcast, was dropped: the App Store "
      "description advertises it, but it is not available in version 6.4.5. Task IDs were kept so they match the raw data.",
      widths=[1.2, 9, 5])
if metrics:
    o = metrics["overall"]
    para(f"**Participants and devices.** {len(o['participants'])} team members ({', '.join(o['participants'])}), all regular JESR "
         f"users, on their own iPhones ({', '.join(o['devices'])}), app version 6.4.5, over Wi-Fi. Each task was performed once by one "
         "member. For each attempt we recorded the time, success, errors, assists, taps and the visited screens. The optimal "
         "taps and screens are the shortest path, as determined by the team. No payment was completed: "
         "reaching the payment screen counted as success.")
    para("**Response times** (M5) were taken once for each measure: cold launch, warm launch, login, transit-time "
         "load and wallet-balance load.")
else:
    pending("data/sessions.csv")

# ----------------------------------------------------------------------------- 3 findings
doc.add_heading("3. Findings", level=1)
if metrics:
    T = {t["task"]: t for t in metrics["tasks"]}
    o = metrics["overall"]
    table(["Task", "Member / device", "Success", "Time (s)", "Errors", "Taps (optimal)", "Tap eff.", "Screens S / N / R", "Lostness"],
          [(f"{t['task']} {t['name']}", f"{t['participant']} / {t['device']}", "Yes" if t["success"] else "No", fmt(t["time_s"]),
            t["errors"], f"{int(t['taps'])} ({int(t['optimal_taps'])})", fmt(t["tap_efficiency"], 0, True),
            f"{int(t['screens_total'])} / {int(t['screens_distinct'])} / {int(t['screens_optimal'])}", fmt(t["lostness"], 2))
           for t in metrics["tasks"]],
          "Measured results per task (S = screens visited, N = distinct screens, R = screens on the optimal path)", size=8)

    doc.add_heading("3.1 M1 Task success rate and M3 Error rate", level=2)
    para(f"All {o['tasks']} tasks were completed ({o['success_rate']:.0%}) with **{o['errors_total']} errors and "
         f"{o['assists_total']} assists**. No member opened a wrong screen, had an input rejected or needed help. "
         "Because the members are regular users, this shows that the app supports experienced travellers well. "
         "It does not prove the same for first-time users (Section 4.1).")

    doc.add_heading("3.2 M2 Time on task", level=2)
    para(f"Measured times range from {fmt(T['T1']['time_s'])} s (T1: the transit time is already on the Home screen) to "
         f"{fmt(T['T4']['time_s'])} s (T4: buying a toll ticket). The two paid vehicle services, T4 and T5, take "
         f"{fmt(T['T4']['time_s'])} s and {fmt(T['T5']['time_s'])} s, which is "
         f"{(T['T4']['time_s'] + T['T5']['time_s']) / o['time_total']:.0%} of all measured task time. "
         f"The ISO/IEC 25022 time-based efficiency (M7) is {o['time_based_eff_per_min']:.1f} goals per minute; "
         "the very fast T1 and T6 raise this average considerably.")
    figure(FIG / "fig_time_on_task.png", "Measured time on task per task")

    doc.add_heading("3.3 M4 Navigation efficiency", level=2)
    para(f"**Lostness is 0.00 for every task**: each member visited exactly the screens of the optimal path, with no detours or back "
         f"navigation (S = N = R). The menu structure is shallow, with at most {int(max(t['screens_total'] for t in metrics['tasks']))} "
         f"screens per task. **Tap efficiency, however, is only {o['tap_efficiency_overall']:.0%}** overall: "
         f"{int(o['taps_total'])} taps were used where {int(o['optimal_taps_total'])} would be enough. All extra taps come from data entry, "
         f"not from navigation. T4 needed {int(T['T4']['extra_taps'])} extra taps and T5 {int(T['T5']['extra_taps'])} to register "
         f"the vehicle (and, for insurance, driver data), because no vehicle was stored yet. T3 needed {int(T['T3']['extra_taps'])} "
         "extra taps to delete the pre-filled top-up amount and type 50.")
    figure(FIG / "fig_taps.png", "Taps used per task, split into the optimal path and extra taps with their cause")

    doc.add_heading("3.4 M5 System response time", level=2)
    if metrics["response"]:
        table(["Measure", "Seconds", "Device", "Network", "Verdict"],
              [(r["measure"], fmt(r["seconds"]), r["device"], r["network"], r["verdict"]) for r in metrics["response"]],
              "Response times (one reading each)")
        cold = next((r for r in metrics["response"] if r["measure"] == "cold_launch"), None)
        warm = next((r for r in metrics["response"] if r["measure"] == "warm_launch"), None)
        if cold and warm:
            para(f"All in-app responses are at or below 0.3 s, which feels instant [7]. The exception is the **cold launch at "
                 f"{fmt(cold['seconds'])} s**, above the 5 s that Android vitals classifies as excessive [9] (an Android benchmark, "
                 f"used here as a cross-platform reference) and {cold['seconds'] / warm['seconds']:.1f}× the warm launch "
                 f"({fmt(warm['seconds'])} s). The delay is concentrated at the moment a traveller opens the app.")
        figure(FIG / "fig_response_times.png", "Measured response times against the 1 s and 5 s limits")
    else:
        pending("data/response_times.csv")

    doc.add_heading("3.5 Screenshots", level=2)
    para("Figures 4 and 5 show the two information tasks. The screens of the paid flows follow in Section 4.1.")
    if not screenshots("findings"):
        pending("screenshots: Home screen with transit time and Assistance header; e-Wallet top-up screen with the pre-filled "
                "amount; Round trip Package → choose car; add-vehicle form; insurance driver / policy information; splash screen "
                "during the 6.2 s cold launch – save in screenshots/ and list in screenshots/captions.csv")
else:
    pending("no session data yet – fill data/sessions.csv and data/response_times.csv, then run analyze.py and build_report.py")

# ----------------------------------------------------------------------------- 4 analysis
doc.add_heading("4. Analysis and Recommendations", level=1)
doc.add_heading("4.1 Overall usability analysis", level=2)
narrative_section("analysis", "analysis (analysis/narrative.md)")
screenshots("analysis")
doc.add_heading("4.2 Recommendations", level=2)
narrative_section("recommendations", "recommendations (analysis/narrative.md)")
doc.add_heading("4.3 Limitations", level=2)
narrative_section("limitations", "limitations (analysis/narrative.md)")

# ----------------------------------------------------------------------------- 5 conclusion
doc.add_heading("5. Conclusion", level=1)
narrative_section("conclusion", "conclusion (analysis/narrative.md)")

# ----------------------------------------------------------------------------- references
doc.add_heading("References", level=1)
refs = [
    "ISO 9241-11:2018, Ergonomics of human-system interaction – Part 11: Usability: Definitions and concepts. ISO, 2018.",
    "ISO/IEC 25010:2023, Systems and software engineering – SQuaRE – Product quality model. ISO, 2023.",
    "ISO/IEC 25022:2016, Systems and software engineering – SQuaRE – Measurement of quality in use. ISO, 2016.",
    "W. Albert and T. Tullis, Measuring the User Experience, 3rd ed. Morgan Kaufmann, 2022.",
    "J. Sauro and J. R. Lewis, Quantifying the User Experience: Practical Statistics for User Research, 2nd ed. Morgan Kaufmann, 2016.",
    "J. Nielsen, \"Why You Only Need to Test with 5 Users,\" Nielsen Norman Group, 2000. nngroup.com/articles/why-you-only-need-to-test-with-5-users",
    "J. Nielsen, \"Response Times: The 3 Important Limits,\" Nielsen Norman Group, 1993/2014. nngroup.com/articles/response-times-3-important-limits",
    "P. A. Smith, \"Towards a practical measure of hypertext usability,\" Interacting with Computers, 8(4), 365–381, 1996.",
    "Android Developers, \"App startup time\" (Android vitals). developer.android.com/topic/performance/vitals/launch-time",
    "Gulf News, \"King Fahd Causeway sees record 33m passengers in 2024,\" 2025.",
    "King Fahd Causeway Authority, \"JESR | جسر\" app, Apple App Store, id1482105365 (accessed Dec. 2026).",
    "King Fahd Causeway Authority, \"E-Services,\" kfca.sa/en/eservices (accessed Dec. 2026).",
    "Apple, Human Interface Guidelines – Accessibility (minimum 44×44 pt hit targets). developer.apple.com/design/human-interface-guidelines",
    "Google, Material Design 3 – Accessibility: touch targets (48×48 dp). m3.material.io",
    "W3C, Web Content Accessibility Guidelines (WCAG) 2.1, Success Criterion 1.4.3 Contrast (Minimum), 2018.",
]
for i, r in enumerate(refs, 1):
    p = para(f"[{i}] {r}", size=9, space_after=2)

# ----------------------------------------------------------------------------- LLM declaration
doc.add_heading("LLM Usage Declaration", level=1)
para("We used an LLM, Claude (Anthropic, model Claude Opus 5.5, used through Claude Code), for: (a) collecting and "
     "structuring candidate usability metrics and their literature references; (b) designing the test protocol, "
     "and writing the analysis scripts (analysis/analyze.py, analysis/build_report.py) that compute the "
     "metrics and draw the graphs; and (c) drafting the report text, including the analysis and recommendations based on our "
     "data. The LLM did not use the app and produced no measurement data: all task times, success and error codes, tap "
     "counts, screen paths and response times were collected by the team on real devices. The team reviewed the "
     "text and checked every number against the raw data.")

doc.save(OUT_DOCX)
print("saved", OUT_DOCX)

# ----------------------------------------------------------------------------- PDF via MS Word (Windows)
if sys.platform == "win32" and "--no-pdf" not in sys.argv:
    pdf = OUT_DOCX.with_suffix(".pdf")
    ps = (f"$w=New-Object -ComObject Word.Application; $w.Visible=$false; "
          f"$d=$w.Documents.Open('{OUT_DOCX}'); $d.SaveAs([ref]'{pdf}',[ref]17); $d.Close(); $w.Quit()")
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    print("saved", pdf if r.returncode == 0 and pdf.exists() else f"PDF export failed: {r.stderr.strip()[:300]}")
