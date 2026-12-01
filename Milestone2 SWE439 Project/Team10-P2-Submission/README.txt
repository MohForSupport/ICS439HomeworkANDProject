SWE 439 Project - Team 10 - Milestone 2 (Part 2: Execution, Part 3: Final Report)
Impact of Extract Method Refactoring on Coupling, Cohesion and Size:
God Class and Code Clone Smells in Three Open-Source Java Libraries

Team 10, Section 02: Abdelrahman Osman (202253120), Mohammed Alroomi (202250760),
                     Mohammed Alabdullatif (202346910), Ayman Musalli (202270440)

CONTENTS
  Team10-Final-Report.pdf / .docx   Final report (Part 3) in the official SWE439 Project Template; includes the execution
                                    details, before/after metrics, statistics, discussion and threats to validity
  Team10-P2-Report.pdf / .docx      Part 2 execution report: the six applied refactorings with code screenshots
                                    (diff views), test results and the metric values after each refactoring
  Team10-P2.xlsx                    Metric values after each refactoring and the differences from the baseline
  Team10-P1.xlsx                    Baseline data from Milestone 1 (unchanged), i.e. the "before" data file
  Team10-Presentation.pptx / .pdf   Slides for the recorded 4-5 minute video; the speaker script is in the slide notes
  Team10-Presentation-Script.txt    The same speaker script as plain text
  experiment/                       Everything needed to reproduce the results

RESULTS IN ONE PARAGRAPH
  Six Extract Method refactorings (3 God Class, 3 Code Clone), each on its own copy of the pinned release. All six
  preserved behaviour (Text 1,838, Validator 1,147, Codec 19,856 tests; no new failing test) and only the refactored
  class changed. CBO and TCC never changed; RFC +1 in 5/6 (exact Wilcoxon p = 0.0625); LCOM* rose in 6/6 (p = 0.031,
  H0.3 rejected) by exactly 1 - (1 - LCOM*) * m / (m + 1); LOC +3..+6 for God Classes, -11..0 for clones (p = 0.81).
  All three clones were removed; all three God Classes are still detected.

TEAM10-P2.XLSX SHEETS
  Info                   Team, treatment, tools, environment, conventions, sheet guide
  Refactorings           The six refactorings: extracted code, new method signature, diff size, tests, behaviour preserved
  Before-After           Before, after, d (formula) and %d (formula) of CBO, RFC, LCOM*, TCC, LOC, WMC, NOM for S1-S6
  Metric Changes (long)  The same data, one row per refactoring and metric (filterable)
  Descriptive Stats      Mean/median/sd/min/max of d, overall and per smell type (formulas over Before-After)
  Hypothesis Tests       Exact Wilcoxon signed-rank test per metric, effect size and decision
  Method Level           CK method metrics of the source and extracted methods, before and after
  Smell Status           PMD GodClass verdict and CPD clone groups before and after
  Test Results           mvn test totals of the 3 baselines and the 6 refactored versions
  CK Target Classes      All CK class columns of the six target classes, before and after

EXPERIMENT FOLDER
  scripts/run_phase2.sh       End to end: clone, create one git worktree per smell and apply its patch, measure, test, analyse
  scripts/measure.sh          CK 0.7.0 + PMD 7.28.0 GodClass + CPD (50 tokens) on one checkout (same commands as Milestone 1)
  scripts/run_tests.sh        mvn test on one checkout (release-only plugins such as RAT/Checkstyle/JaCoCo skipped)
  scripts/analyze.py          Differences, descriptive statistics, exact Wilcoxon tests -> results/analysis.json
  scripts/test_results.py     Parses the Maven logs and compares each run with its baseline
  scripts/build_p2_excel.py   Builds Team10-P2.xlsx
  scripts/make_p2_figures.py  Figures (methodology, deltas, % change, method LOC, diff views of the six refactorings)
  scripts/build_final_report.py, build_p2_report.py, report_kit.py   Fill the official template
  scripts/build_slides.py     Builds the presentation
  scripts/office_export.ps1   Windows + Microsoft Office: recalculates the workbook and exports PDFs
  scripts/design.py           Experiment design text from Milestone 1 (shared by all documents)
  results/patches/            The six refactorings as git patches against the release commits
  results/baseline-rerun/     CK/PMD/CPD output of the baseline re-measured in Milestone 2 (identical to Milestone 1)
  results/after/S<i>-<project>/   CK/PMD/CPD output of the whole project after refactoring S<i>
  results/tests/              Maven logs (crlf-checkout/: first Codec runs with Windows line endings, see below)
  results/analysis.json       All numbers used in the documents
  results/figures/            All figures
  results/versions.csv        Release tags and commits
  tools/godclass-ruleset.xml  PMD ruleset (GodClass rule, default thresholds)

REQUIREMENTS
  git, Java 11+ (we used Eclipse Temurin 25.0.2 on Windows 11), PMD 7.28.0, Maven 3.9 (we used 3.9.11),
  Python 3 with openpyxl, matplotlib, pillow, scipy, python-docx, python-pptx and pymupdf, and Excel or LibreOffice
  to store the workbook's formula values.

REPRODUCE (run from the folder that contains experiment/; Git Bash on Windows)
  1. Put the CK jar into experiment/tools/:
       https://repo1.maven.org/maven2/com/github/mauricioaniche/ck/0.7.0/ck-0.7.0-jar-with-dependencies.jar
       (SHA-1 4c6e012e0fe3525c98f4cd4794336ed93faa1378). PMD and Maven must be on the PATH, or unpacked as
       experiment/tools/pmd-bin-7.28.0 and experiment/tools/apache-maven-3.9.11.
  2. Clone, refactor, measure, test and analyse (about 25 minutes; Maven downloads dependencies on the first run):
       bash experiment/scripts/run_phase2.sh
  3. Build the documents:
       python experiment/scripts/make_p2_figures.py
       python experiment/scripts/build_p2_excel.py Team10-P2.xlsx
       python experiment/scripts/build_final_report.py SWE439_Project_Template_261.docx Team10-P1.xlsx Team10-Final-Report.docx
       python experiment/scripts/build_p2_report.py SWE439_Project_Template_261.docx Team10-P2-Report.docx
       python experiment/scripts/build_slides.py Team10-Presentation.pptx
     then open and save Team10-P2.xlsx once in Excel/LibreOffice (or: powershell -File experiment/scripts/office_export.ps1
     -Recalc Team10-P2.xlsx) and export the .docx/.pptx files to PDF.

NOTES
  - The projects must be checked out with Unix line endings (run_phase2.sh does this). With Windows line endings some
    Commons Codec tests that hash text files (Crc16Test with LICENSE.txt, GitIdentifiersTest) fail even on the
    unmodified baseline; those first logs are kept in results/tests/crlf-checkout/. The metrics are not affected:
    the Windows (CRLF) measurement is identical to the Milestone 1 measurement on macOS and Linux.
  - On Windows, 5 Commons Codec tests in GitIdentifiersTest still fail on the unmodified baseline (symbolic links need
    administrator rights; Git tree ids depend on Unix file modes). S5 and S6 fail exactly the same tests and the
    Metaphone and Base32 tests pass. On Linux/macOS these tests are expected to pass.
  - The cloned projects, the worktrees, the CK jar, PMD, Maven and the Maven repository are not included (large); the
    steps above restore them exactly.
