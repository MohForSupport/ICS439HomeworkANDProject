<!-- Copy this file to narrative.md and fill it in AFTER analyze.py has run on the real data.
     Every claim must point to a number in results/tables.md or a screenshot.
     Images: ![caption](screenshots/file.png)   Bullets: "- text"   Bold: **text** -->

## Findings commentary
- **M1 Success:** which tasks fell below 78% and why (what users did instead).
- **M2 Time:** slowest task, the spread between users, and where in the flow the time went.
- **M3 Errors:** the most common error types, with the screen where each happened.
- **M4 Navigation:** tasks with lostness > 0.4 and the wrong menus users opened.
- **M5 Response time:** which loads went over 1 s or 5 s.

## Analysis
Overall verdict per ISO 9241-11 dimension (effectiveness = M1/M3, efficiency = M2/M4/M5/M7).
Tie together problems seen in several metrics (e.g. a task with low success AND high lostness = findability problem).
Novice vs experienced, learnability. Compare with the 78% benchmark and the response-time limits.

## Recommendations
- **R1 (problem → evidence → change → expected metric effect).** e.g. "Toll ticket hidden under Services (T4 lostness 0.52, 3/6 users opened Wallet first) → put 'Buy toll ticket' on the Home screen → expected optimal taps 6 → 2, success above 80%."
- **R2 ...**
- **R3 ...**

## Conclusion
3-5 sentences: key results with numbers, the biggest problems, and the expected impact of the recommendations.
