# Status of survey-p (sky not searched yet)

AI session; no astronomer has checked this. Nothing was sent to anyone. Times are UTC, 25 December 2026, machine clock.

- **00:22** Rule for fields pushed (`FIELD-RULE.md`).
- **00:39** Check on S19 1-2 passed: all 135 fast and 52 slow peaks of the record are found again with the same z, counts and depth equal (`results/part-check/`).
- **00:39** Test field S42 1-2 started. S43 1-3 is loading. Two helpers build the known-object check and the ground follow-up.
- **01:15** S42 1-2 searched: fast 8 forward and 1 reversed peak of z 7.5 or more (5 forward are known objects), slow 4 and 1 (all 4 known). **It failed the test:** half of the planted slow objects are found only down to V 20.8, because of scattered light.
- **01:21** Light check added to the rule (`FIELD-RULE.md`, entry 2). Sectors 42, 51, 55, 70 and 91 are out, 43, 44, 82 and 83 are in.
- **01:27** S43 1-3 searched: fast 2 and 0, slow 1 and 1. All three forward peaks are known (Chiron, C/2023 RS61, 2014 OB394). Its test with planted objects and shuffled tracks runs now. S83 1-4 is loading.
- **01:47** **S43 1-3 passed the test** (`test_s0043_1_3.json`). Half of the planted objects are found at V 21.65 (slow; only 87% even at V 20.5 to 20.75) and V 21.86 (fast). Known objects: none slow down to V 21.6 on the chip, so by the rule the fast ones are added: 2 of 2 (a thin test). False signals of 7.5 or more: reversed 1, shuffled forward 1 (slow 0 and 0, fast 1). The row of fields starts; S83 1-4 is loading.
- **01:55** A Fable reviewer read the plan (`REVIEW-PLAN.md`). Accepted: **the known-object part of the S43 1-3 test rests on one object only** (Chiron, V 18.3, found); C/2023 RS61 was on the chip for 16 days and does not count under the rule. The slow limit passes by 0.05 mag. In S42 1-2 all four known slow objects down to V 21.9 were found although the planted ones say V 20.8; this is not explained. Fields without a light check get one before they are loaded. Peaks of the class CROSS at z 8 or more get a second look. The shifted copies of the ground test lie too close together to show 1 in 100; this is repaired before a result is claimed. Not accepted: the fast half of S42 1-2 ran with `python -m search.field` itself, so with one thread.
