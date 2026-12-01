# JESR usability metrics (analyze.py)

Source: data/sessions_template.csv, data/response_times_template.csv. One attempt per task by one experienced team member.

## Measured per task

| Task | Who / device | Success | Time (s) | Errors | Assists | Taps (opt.) | Tap eff. | Screens S/N/R | Lostness |
|---|---|---|---|---|---|---|---|---|---|
| T1 Check transit time | P1 / iPhone 13 | 1 | 0.2 | 0 | 0 | 0 (0) | 100% | 1/1/1 | 0.00 |
| T3 Wallet top-up (50 SAR) | P3 / iPhone 15 Pro | 1 | 7.0 | 0 | 0 | 8 (4) | 50% | 4/4/4 | 0.00 |
| T4 Buy toll ticket | P4 / iPhone 11 | 1 | 17.0 | 0 | 0 | 25 (10) | 40% | 4/4/4 | 0.00 |
| T5 Buy car insurance | P2 / iPhone 15 Plus | 1 | 15.0 | 0 | 0 | 24 (7) | 29% | 5/5/5 | 0.00 |
| T6 Find assistance | P3 / iPhone 15 Pro | 1 | 1.0 | 0 | 0 | 1 (1) | 100% | 1/1/1 | 0.00 |

Overall: success 100% (5/5), errors 0, assists 0, taps 58 vs 22 optimal (tap efficiency 38%), mean lostness 0.00, time-based efficiency 75.2 goals/min

## Extra taps per task

| Task | Taps | Optimal taps | Extra taps | Cause |
|---|---|---|---|---|
| T1 | 0 | 0 | 0 | – |
| T3 | 8 | 4 | 4 | changing the pre-filled amount |
| T4 | 25 | 10 | 15 | registering a vehicle |
| T5 | 24 | 7 | 17 | registering a vehicle + driver data |
| T6 | 1 | 1 | 0 | – |

## Response times (measured, one reading each)

| Measure | Seconds | Device | Network | Verdict | Notes |
|---|---|---|---|---|---|
| cold_launch | 6.2 | iPhone 15 Pro | WiFi | excessive (≥ 5 s) |  |
| warm_launch | 0.3 | iPhone 15 Pro | WiFi | flow kept (≤ 1 s) |  |
| traffic_info | 0.2 | iPhone 15 Plus | WiFi | flow kept (≤ 1 s) | Very instance just a time for transition |
| wallet_balance | 0.2 | iPhone 13 | WiFi | flow kept (≤ 1 s) | Very instance just a time for transition |
| login | 0.2 | iPhone 13 | WiFi | flow kept (≤ 1 s) | Instant, log in is appearing as soon as I open the app |
