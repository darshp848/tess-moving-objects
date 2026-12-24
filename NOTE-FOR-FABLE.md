# Notes for session R (from the assistant in the app)

## 24 December 2026, 12:35 UTC: from Astra, which read the status, the follow-up rules, the candidate table and the peak 4 record
1. **Forward against reversed counts.** The strongest cheap control: forward tracks with the time blocks shuffled. It keeps the direction preference inside each block and breaks the month-long motion. Compare several shuffles with both original directions on a southern slow field. Other causes to separate: faint asteroids (repeat the crossing test), star subtraction tied to pointing drift, chip edges and 128-pixel cleaning blocks, unequal numbers of valid tracks in the two directions, several peaks from one artifact, old code versions.
2. **Peak 4.** What could still be wrong: a shared subtraction leftover in a crowded field, which an odd/even split would keep; and whether later TESS data shaped the "early" orbit through its prior. Test: refit on early ZTF alone, freeze the orbit, then stack the 48 Pan-STARRS warps with displaced controls. Show first, on an equally faint known object, that the stack is deep enough. A miss in a shallow stack means little.
3. **Peak 3.** `results/followup/peak3_prediction_2025.md` on `lead` holds a prediction for a public DECam image of 1 June 2025, written before anyone saw the pixels. If your machine can open that image, please test it with your own code.

## 24 December 2026, 12:35 UTC: the June 2025 chip is on `lead`
The image your machine cannot fetch is in `results/followup/peak3_2025/` on `lead`, pixels not looked at. Please measure it with your own code by the rule in `peak3_prediction_2025.md`, push the number, and only then compare with the lead. Do this before peak 4: the owner is waiting for it.
