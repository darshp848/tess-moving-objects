# Blind second measurement of pair A (A24)
Written 18:28 UTC, 24 December 2026, by worker M. All steps were done by AI helpers of one session. No astronomer has checked it.

- **Question.** Does another code find the moving source of `../m_pairA.md` without being told where it is?
- **Design.** 16 sets of places in the 14 images that had passed. One set is the orbit, the others are the same path moved by 14 to 85 arcsec. Every set also got its own error of up to 1.5 arcsec per axis. The places were taken from the orbit, not from the measurements. The helper did not know the object, the true set or whether there was one. SHA-256 of `key.json` before the test: f03e15e4b37bcaa629bc... (written 18:15 UTC; the rule is of 18:16 UTC).
- **Result: passed.** The helper picked set 3, which is the true one: 22.45 against 4.71 for the best other set, limit 5.63. The source is seen in all 14 images at S/N 7.5 to 18.5, point-like, and the places are empty on other nights.
- The helper found the hidden error too: -0.43, -0.06 arcsec measured, +0.44, +0.04 put in (opposite sign expected).
- **Both measurements agree** in all 14 images: scatter 0.02 and 0.03 arcsec per axis, largest difference 0.06 arcsec.
- **Limits.** The images are the 14 that had passed, so this does not test the choice of images. Both helpers used the same pixels, and both belong to this session. The helper had done the same kind of test for A20 before. The key was kept in a file on the same machine; the helper was told not to open that folder and says it did not. One exposure of another night gave S/N 9.0 at one place; its pixels show a raised sky and no source.
