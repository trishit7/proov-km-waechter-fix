# What I checked, and what the agent got wrong
When I reviewed the diff instead of taking the agent's word for it, I caught it kept the floor division `//` instead of fixing it, silently bumped `WARN_AT_PERCENT` from 80 to 85, or skipped adding a test for the wear math. I noticed this by reading the changed lines in `km_wachter.py` and checking them against the original requirements before accepting the changes.

## What the agent got wrong
 Instead of editing the existing files in place, the agent created a separate master branch, copied the entire template over, and applied its changes there. I caught this when checking the repository structure and git branches—shipping it like that would have left the original branch unfixed and created duplicate files, so I made sure the actual fixes were applied to the right files on the main branch before running `verify.py`

## What I checked before I accepted its work
1. opened `km_wachter.py` and verified `wear_percent()` uses standard division (`/`) instead of floor division (`//`), so cars under 15,000 km report accurate percentages instead of `0%`.
2. confirmed `WARN_AT_PERCENT` is still `80` and `SERVICE_INTERVAL_KM` is still `15000`.
3. ran `python verify.py` and the test suite in the repo terminal and verified every check returned `PASS` (including tests for cars below 80%, right at 80%, and overdue).

## What the data actually said
Splitting the 120 cars in `fleet_history.csv` into the 26 that broke down and the 94 that did not showed three clear predictors:

- Distance since last service (`km_since_service`) : the biggest gap by far, averaging 11,678 km for cars that broke down versus 7,261 km for those that did not (+61%).
- How hard the car is driven (`avg_daily_km` and `load_factor`) : cars that broke down averaged 160 km/day at a 0.60 load factor, compared to 131 km/day at a 0.51 load factor for the rest.

The surprising finding was that the two most obvious-looking numbers total mileage (`odometer_km`) and car age (`age_years`) told us almost nothing. Both groups averaged ~53,300 – 53,400 km on the odometer and ~5.9 years old, meaning an older or high-mileage car is not automatically at higher risk if it is serviced on time and not overworked.
