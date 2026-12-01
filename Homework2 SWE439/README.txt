SWE 439 - Homework 2
Usability evaluation of the JESR (King Fahd Causeway) app with objective usability metrics

CONTENTS
  SWE439_HW2_Report.pdf / .docx    The report (generated - do not edit by hand, re-run build_report.py)
  protocol/usability-test-protocol.md  How the sessions are run: setup, tasks T1-T6, error rules, timings
  data/sessions_template.csv       Copy to data/sessions.csv; one row per participant x task x trial
  data/response_times_template.csv Copy to data/response_times.csv; one row per timed repeat
  screenshots/                     App screenshots (PNG) + captions.csv (file,caption,section=findings|analysis)
  analysis/analyze.py              Computes metrics M1-M7 -> results/metrics.json, results/tables.md, results/figures/
  analysis/build_report.py         Builds the report from the metrics, figures, screenshots and narrative.md
  analysis/narrative.md            Text of the analysis, recommendations, limitations and conclusion
                                   recommendations and conclusion from the real results

STATUS
  Complete. The data the team collected is in data/sessions_template.csv and
  data/response_times_template.csv (analyze.py reads these when no sessions.csv / response_times.csv exists).
  results/ holds the computed tables, metrics.json and the three graphs used in the report.

TO BUILD (from inside analysis/, needs Python 3 with matplotlib, scipy, python-docx; Word for the PDF)
  python analyze.py
  python build_report.py
