<!-- Text rendered into Sections 4–5 of the report by build_report.py. Numbers come from results/tables.md. -->

## Analysis
Measured against the ISO 9241-11 dimensions [1], JESR is **effective** for regular users and **efficient to navigate**. It is **inefficient in data entry and at start-up**.

**Effectiveness is high.** All five tasks were completed with no errors and no assists (M1, M3). Lostness was 0.00 for every task (M4), with at most five screens per task. Several design choices stand out as strengths. The Home screen (Figure 4) already shows the information travellers need most: the expected crossing time with a traffic label (T1: 0 taps, 0.2 s), the wallet balance, and tiles for the toll packages and insurance. Assistance is a permanent tab in the bottom navigation bar (Figure 5; T6: 1 tap, 1.0 s). The multi-step purchase flows show a step-progress bar (Figures 7 and 8), so users always know how far they are. The finding and navigating side of the app is well designed.

**The cost is in data entry, not navigation.** Only 38% of all taps (22 of 58) were necessary. All 36 extra taps came from typing or selecting data inside the paid flows:

- **Vehicle registration inside the purchase flow (T4, T5).** When no vehicle is stored, the toll-ticket flow needs 25 taps instead of 10, and the insurance flow 24 instead of 7. The two paid flows make up 80% of all measured task time. They are also the flows that matter most for KFCA, because the E-JESR lane depends on the prepaid toll ticket.
- **Top-up amount entry (T3, Figure 6).** The amount is pre-filled with a recommended value, so a user who wants a different amount must delete it and type the new one. The quick-amount buttons do not help: they only **add** +500, +1000 or +1500 SAR, which is far above a typical crossing top-up. The result is 4 extra taps, which doubles the effort of a top-up (8 instead of 4 taps).
- **Toll ticket is the longest flow even when everything is stored.** The Round Trip Package starts from a Home tile, but with a stored vehicle it still needs 10 taps over three steps (package, vehicle, payment, Figure 7). On the payment step the user again chooses the currency and the payment method. That is more than any other task, although it is the app's main purpose and travellers buy it repeatedly for the same car.

**Start-up is the single slowest moment.** In-app responses were at or below 0.3 s. The cold launch, however, took 6.2 s, over the 5 s reference limit and 20.7× the warm launch (M5). Travellers typically open the app from a closed state just before crossing, often on mobile data, so this delay hits every trip.

**First-time users are the group at risk.** A new user has to register their vehicle inside the paid flows. In our data every extra tap came from the first-use situation, so the app currently serves people who already use it far better than new travellers. The App Store description also still advertises a live broadcast that is not in version 6.4.5 (task T2 had to be dropped). That mismatch between expectation and product hurts a first impression.

## Recommendations
Each recommendation addresses a measured problem and states the expected effect on the same metric.

- **R1 – Reduce cold-launch time (M5: 6.2 s → target < 2 s).** Show a cached Home screen with the last known transit time immediately, and load the live data and non-essential modules (the two partner advertising banners on Home, notifications, analytics) after the first screen is shown. The 0.3 s warm launch shows that the Home screen itself can render quickly. Expected effect: more than 4 s saved every time the app is opened at the border.
- **R2 – Take vehicle registration out of the purchase flow (M4: T4 25 → 10 taps, T5 24 → 7 taps).** Ask for the vehicle once, at sign-up or from the profile, and offer plate scanning with the camera instead of typing. Expected effect: tap efficiency of T4 from 40% to 100% and of T5 from 29% to 100%, and no typing while in the queue.
- **R3 – Reuse stored data across services (M4, M2).** Vehicle and driver data entered for insurance (T5) should pre-fill the toll flow, and the other way round, so the same data is never typed twice.
- **R4 – Useful quick amounts for the wallet top-up (M4: T3 8 → 4 taps or fewer).** Replace the additive +500 / +1000 / +1500 buttons with amounts that set the value directly and match a crossing (e.g. 50 / 100 / 200 SAR), and clear the amount when the user starts typing. Expected effect: T3 tap efficiency from 50% to 100%.
- **R5 – Remember the last choices in the toll-ticket flow (M2, M4: fewer than the current 10 taps).** Pre-select the last vehicle, currency and payment method, and offer a "Buy again for [plate]" action on the Round Trip Package tile for returning users. Expected effect: the app's most important paid task becomes almost as short as the information tasks.
- **R6 – Keep the strengths and fix the store listing.** Keep the crossing time and wallet balance on Home (T1), Assistance in the bottom bar (T6) and the step-progress bars as they are. Either restore the live broadcast or remove it from the App Store description, so the app delivers what it promises.

## Limitations
- The participants are four experienced team members. Success, error and lostness results therefore show a ceiling effect and say little about novices.
- Each task was performed once by one member, and each response time was read once, on different iPhones and on Wi-Fi only. The results show the size and location of problems, but they are not statistically generalisable.
- Only iOS was tested; Android performance, especially cold start, may differ.

## Conclusion
We compiled 12 objective, non-survey usability metrics and selected five: task success rate, time on task, error rate, navigation efficiency and system response time. We then applied them to five core tasks of the JESR app. JESR proved effective and easy to navigate for regular users: 5/5 tasks completed, 0 errors, lostness 0.00. The crossing time, wallet balance and assistance are each reachable in 0–1 taps. The usability problems lie elsewhere. Only 38% of taps were necessary, because vehicle and amount data are entered inside the purchase flows. The two paid flows take 80% of the task time, and a cold launch takes 6.2 s. Implementing R1–R5 would remove the 36 extra taps, cut the toll ticket and insurance flows to their optimal 10 and 7 taps (and the toll ticket further with "Buy again"), and save more than 4 s on every app start. These changes target exactly the moments where a traveller in the border queue loses time, which would support KFCA's goal of moving more travellers to the prepaid E-JESR lane.
