# JESR App – Usability Test Protocol (SWE 439, Homework 2)

App under test: **JESR | جسر**, the official King Fahd Causeway Authority (KFCA) app
(App Store id1482105365; record the exact version and the store you installed it from).

All selected metrics are **objective and observed**: they come from screen recordings and
a stopwatch, never from questionnaires. Participants are not asked to rate anything.

---------------------------------------------------------------------------------------
## 1. Setup (do once per participant)

1. Device: note model and app version (Profile / About, or the store page).
2. Turn on screen recording **with touches visible**:
   - Android: Settings → Developer options → *Show taps* ON, then use the built-in screen recorder.
   - iPhone: Control Centre → Screen Recording (iOS does not draw taps; the observer counts
     taps live on the tally sheet instead).
3. Wi-Fi or 4G/5G: write down which. Use the same network type for every participant if possible.
4. Start each participant from the **same state**: app installed, logged in with their own account
   (or a test account), on the Home screen, no other app in front.
5. **No payments.** Every purchase/top-up task ends at the screen that asks for payment
   (card / Apple Pay / mada). Reaching that screen = success. Press Back; never pay.

## 2. Participants

- At least **5 participants** (Nielsen: 5 users find most problems). The 4 team members plus 1–4
  others. Record for each: first-time user of JESR (yes/no) and how often they cross the causeway.
- Mix: try to have ≥ 2 people who have never used the app (novices).

## 3. Observer rules

- Read the task card aloud exactly as written, then say "start". Time starts at "start" and stops
  when the participant reaches the end screen or says "I give up", or at the **time limit (3 min)**.
- Do not help. If the participant asks, say "do what you would do if you were alone".
  If you must help to continue, write it as an **assist** (the attempt then counts as a failure).
- Count as an **error**: a tap that leads to a wrong screen and the user goes back, a wrong input
  that the app rejects (validation message), opening an unrelated menu, or a tap on a non-interactive
  element the user expected to work. Write a short note for each error.
- Count every tap/swipe that is meant to act (scrolls count as 0; a swipe used to switch tabs counts as 1).
- Write the **screens visited** in order (e.g. Home > Services > Wallet > Top-up). The analysis needs
  total screens visited (S) and distinct screens (N).

## 4. Tasks (core functions of the app)

| ID | Task card read to the participant | End screen (success) | Optimal taps* | Optimal screens* |
|----|-----------------------------------|----------------------|---------------|------------------|
| T1 | "You plan to cross to Bahrain now. Find out the current expected crossing (transit) time." | Screen showing transit / waiting time | fill in | fill in |
| ~~T2~~ | *Dropped: the live broadcast is not available in app version 6.4.5. IDs kept unchanged.* | – | – | – |
| T3 | "Check how much balance is in your JESR wallet, then start topping it up by 50 SAR." | Payment method screen for the 50 SAR top-up | fill in | fill in |
| T4 | "Buy a prepaid crossing (toll) ticket for your car." | Payment screen for the toll | fill in | fill in |
| T5 | "Get causeway car insurance for a 3-day trip." | Insurance quote / payment screen | fill in | fill in |
| T6 | "Find the KFCA contact / support phone number or chat." | Contact information visible | fill in | fill in |

\*Before the sessions, one team member who knows the app performs each task the **shortest way**
3 times and writes down the minimum taps and the minimum number of screens (including the start and end
screen). These are the "optimal" values used for tap efficiency and lostness.

If a feature does not exist in your version (e.g. live broadcast removed), replace that task and write why.

**Learnability:** after all six tasks, run **T1, T3 and T4 again** (trial 2) without reading the steps again.

## 5. Response-time measurements (system side, no participants needed)

Using one device on one network, from a screen recording (read times frame-by-frame):

| Measure | Start | End | Repeats |
|---------|-------|-----|---------|
| Cold launch | Tap on app icon (app fully closed / swiped away) | Home screen is usable (content, not spinner) | 5 |
| Warm launch | Tap on icon with app in background | Home usable | 5 |
| Traffic / transit info load | Tap on the entry | Transit time is shown | 5 |
| Wallet balance load | Tap wallet | Balance number shown | 5 |
| Login (if asked) | Tap "Login" after entering data | Home shown | 3 |

## 6. Screenshots to collect (needed for the report)

Save as PNG in `screenshots/` and list them in `screenshots/captions.csv`:
Home screen; T1 end screen; wallet and top-up screen; toll purchase screen; insurance
screen; contact screen; **every screen where an error happened** (most important for the analysis);
any spinner/loading screen that took long; any message in Arabic-only or English-only text; the
smallest buttons you noticed.

## 7. What to send back

1. `data/sessions.csv` (one row per participant × task × trial) – template provided.
2. `data/response_times.csv` – template provided.
3. `screenshots/` + `screenshots/captions.csv`.
4. Screen recordings (optional but useful: timings can be re-measured from them).
