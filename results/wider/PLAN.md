# Test plan of session V

## Diagnosis, written 24 December 2026 16:52 UTC, before loading pixels
Question: why does the blind list hold no peak at all for bright catalogued objects (2026 GW20, V 20.2, S5 1-4, expected S/N about 40)?
Run: load S5 1-4, clean fast with the frozen settings, then (1) sum along the catalogue track with no search, (2) look at the weight D along that track, (3) look for the object within 100 px of the catalogue place.
Reading: a strong sum on the track means the search or a later step dropped it. Low weight means a masked star. Signal away from the track means the catalogue place is wrong. None of these: the listed V or the object is not as said.

## Ixion, added before loading (the diagnosis field changes from S5 1-4 to S39 1-3)
2026 GW20 rests on a 7-day orbit, so its catalogue place says little. Ixion (44-year orbit, V 19.4, x 98 y 166) is the bright miss with a sound place. Load rows 0 to 256 of S39 1-3, slow settings. Same three checks as above.
