# Test: mask asteroids to V 21.5 instead of V 19 (written 24 December 2026, 13:50 UTC, before the run)

Reason: `fable-review` found that light of asteroids with V 19 to 22 lifts forward peaks at 14 px/day and more, which reversed tracks cannot show.
Field: S9 1-3, fast range, the field with the largest forward excess. Same code; only `TESS_MASK_V=21.5` and `TESS_TRACK_V=21.5` (tracks for the fainter asteroids) differ.
- If the reason is right: unexplained forward peaks at z >= 7.5 and at z >= 6.5 with 14 px/day and more fall to about the reversed number, and known objects keep their z within 0.5.
- If the forward excess stays, the cause is something else.
- Whatever comes out: no field is run again with the new mask today and no candidate is removed because of this one test. It is used to state the false-alarm rate, and to look at single peaks.
