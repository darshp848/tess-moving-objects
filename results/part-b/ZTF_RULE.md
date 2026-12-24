# Standard ZTF rule for peaks of worker B, written 24 December 2026, 12:33 UTC

It applies to every forward peak at z >= 7.5 with a clean picture and no known object, from S17 1-4 on. It is fixed before any ZTF image of these places is looked at.

- **Data:** all usable ZTF difference images within 13 days of mid-sector, listed by IRSA. All bound orbits that fit the TESS track (4.5 to 45 au from TESS in the fast range, 10 to 80 in the slow range), position error 12", speed error 0.5"/day.
- **Is the test able to see it?** 24 sources injected at r1 = V - 0.5 and 24 at r2 = r1 + 0.3. Found = within 3" of its track and S/N above the best of the 24 empty regions. If fewer than 12 of 24 are found at r1, a miss counts for nothing.
- **Pass, step 1:** S/N at least 1.0 above the best of 24 empty regions, within 6" of the TESS place, even and odd images each within 3" of the same place.
- **Pass, step 2 (only after step 1):** `tools/b/arc.py` predicts the place in images 13 to 25 and 25 to 45 days away. The new images alone must beat all 300 shifted places in at least one of the two windows, and must beat 95% of them in the windows taken together where the images are deep enough.
- Step 1 alone: "linked candidate". Steps 1 and 2: "seen from the ground in images not used in the fit".
