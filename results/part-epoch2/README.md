# Second-epoch tests of the gate-field peaks (rules and boxes: PROTOCOL.md, written before each sector was loaded)

| Peak | Sector | Result |
|---|---|---|
| 3, S23 1-2 (729, 253), z 10.2 | S50 1-2 | One peak in the box at z 6.7 (x 1306.5, y 211.9, 3.59 px/day). It passes the rule (z 6.5). Joint orbit: chi-square 0.11 for 3 degrees of freedom, r 42.4 au, a 50, e 0.33, i 27.9. Unrelated peaks would link like this 0.028 times on average (`chance_peak3_s0050.json`). |
| 4, S19 1-4 (72, 1900), z 9.8 | S59 1-4 | **No match.** 92% of allowed orbits were on the CCD, expected z about 9.5. The five peaks over 7.5 on this CCD are all known objects (V 19.7 to 22.2). The nearest weak peak (718, 1544), z 6.0, is below the limit and fits an orbit badly (probability 0.001). |
| 4 | S73 1-3 | **Match.** The only unidentified peak over 7.5 on this CCD: x 1917.7, y 1536.9, 4.09 px/day, z 8.5, inside the box written down before loading. Orbit with S19: chi-square 0.85 for 3 degrees of freedom, r 35.3 au, a 39.2, e 0.10, i 16.8. Unrelated peaks of z 6.5 or more would link like this 0.030 times on average (`chance_peak4_s0073.json`). The weak S59 peak does not fit this orbit, so S59 has to be explained. |
