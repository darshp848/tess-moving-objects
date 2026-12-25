# ZTF sums and CFHT images for the open signals (session open-1, groups 4 and 5)

No astronomer has checked this work. Nothing was sent to anyone. Dates are UTC, 25 December 2026. Programs: `open/code/ztf/`. Numbers: `open/ztf.json`.

## CFHT (group 4)
| Signal | Images | Result | Doubt |
|---|---|---|---|
| **C2** | 4 exposures of 40 s, gri filter, 20 July 2020 (day -23), 2501142p to 2501145p | **False by F1 as a steady point of light.** The whole cloud is on the chips. Nothing moves with it except 11 faint matches; each lies within 0.8 arcsec of an entry of the NSC DR2 catalogue made from other years, so none moves. Planted stars found: r 21.7 98 of 100, r 22.4 99 of 100 | One night only. The header zero point was 1.1 to 1.5 mag too bright (thin cloud) and was replaced by 25 to 27 Pan-STARRS stars. A spread-out source or one that fades by more than 0.7 mag is not excluded |
| C39 | 4 of 40 s, day +51 | No test: at most 40% of the cloud on one of the four images, none on the others | |
| C40 | 4 of 40 s, day +51 | No test: the cloud lies off the images | |
| C70 | 3 of 40 s, day -7 | No test: no chip within 0.1 degree of the cloud (the list had asked for a wider circle) | |
| C16 | 2 of 15 s in u, day +50 | Not opened as a test: too shallow in u for r 21 | One HSC exposure of 3 December 2019 is listed (HSCA19544400); its public cutouts were not reached |
| C17, C51 | Gemini and WIRCam pointed images | Not used: small fields, K band or calibration frames | |

**Control for C2.** Two known asteroids in the same four exposures, blurred to a cloud of 43 x 24 arcsec and searched blind the same way: (591295) found 0.5 arcsec from the JPL place at mag 22.45 (JPL V 22.2), with one false chain beside it 162 arcsec away; (514893) found 0.1 arcsec away at mag 21.1 (JPL V 21.1). A third, (785624), was on two of the four images only and could not be tested.

## ZTF sums within 32 days (group 5)
How: every public difference image that holds the middle of the cloud; own star shape as filter; local noise; pixels of catalogued stars and flagged pixels left out; no image above 15% of the weight or above its expected S/N + 2. All tracks of the cloud, grown outward from mid-sector. The same search on 168 equal clouds moved by 22 arcsec steps. Stars are planted one at a time at random orbits of the cloud that the search does not know, inside moved clouds. "Found" means above every moved cloud and within 3 arcsec.
<!-- table -->
| Signal | Images / nights | V (TESS) | S/N expected: TESS brightness / 0.7 mag fainter | Best S/N in the cloud | Highest of 168 moved clouds | p | Planted stars found: V, V + 0.7 | Planted stars above the best of the true cloud: V, V + 0.7 | Reading |
|---|---|---|---|---|---|---|---|---|---|
| K1 | 38 / 16 | 21.6 | 12 / 7 | 8.5 | 7.6 (median 6.1) | 0.006 | 19 of 20, 4 of 20 | -, - | control |
| K2 | 11 / 6 | 21.6 | 7 / 4 | 7.0 | 7.4 (median 4.1) | 0.018 | 5 of 24, 0 of 24 | -, - | control |
| K3 | 19 / 10 | 21.7 | 9 / 5 | 10.7 | 10.1 (median 5.7) | 0.006 | 0 of 20, 0 of 20 | 0, 0 | control |
| C16 | 78 / 21 | 21.1 | 37 / 19 | 7.0 | 13.1 (median 7.7) | 0.734 | 20 of 20, 12 of 20 | 20, 20 | open by the letter of F1; not there at the TESS brightness: 42 of 100 stars 0.7 mag fainter lost |
| C33 | 22 / 8 | 20.9 | 13 / 7 | 5.9 | 6.7 (median 5.6) | 0.278 | 20 of 20, 10 of 20 | 20, 14 | not there at the TESS brightness; fainter by 0.7 mag not excluded. Counts against it; open |
| C59 | 32 / 21 | 21.9 | 10 / 5 | 6.4 | 7.0 (median 6.1) | 0.130 | 12 of 20, 0 of 20 | 12, 1 | no decision: images too shallow |
| C6 | 79 / 18 | 22.0 | 18 / 10 | 9.2 | 10.3 (median 7.9) | 0.172 | 19 of 20, 1 of 20 | -, - | not there at the TESS brightness; fainter by 0.7 mag not excluded. Counts against it; open |
| C4 | 65 / 20 | 22.1 | 8 / 4 | 7.6 | 7.7 (median 6.7) | 0.024 | 11 of 20, 0 of 20 | 11, 0 | no decision: images too shallow |
| C5 | 29 / 21 | 22.4 | 6 / 3 | 7.0 | 7.0 (median 6.2) | 0.018 | 3 of 20, 0 of 20 | 3, 0 | no decision: images too shallow |
| C19 | 67 / 10 | 22.1 | 21 / 11 | 5.1 | 5.9 (median 4.8) | 0.260 | 20 of 20, 20 of 20 | 20, 20 | false by F1: 0 of 120 stars 0.7 mag fainter lost |
| C10 | 78 / 10 | 22.3 | 9 / 5 | 15.8 | 18.1 (median 11.8) | 0.225 | 0 of 20, 0 of 20 | 0, 0 | no decision: images too shallow |
| C35 | 60 / 26 | 22.3 | 13 / 7 | 15.4 | 12.8 (median 6.2) | 0.006 | 3 of 20, 0 of 20 | 0, 0 | POINTER, then passed on 52 unused images (S/N 15.3): see below |
| C46 | 60 / 27 | 22.4 | 10 / 5 | 6.2 | 7.4 (median 6.5) | 0.888 | 18 of 20, 0 of 20 | 18, 3 | no decision: images too shallow |
| C44 | 54 / 24 | 22.6 | 8 / 4 | 9.6 | 9.5 (median 6.7) | 0.006 | 1 of 20, 0 of 20 | 0, 0 | POINTER: above all moved clouds; needs unused images |
| C49 | 39 / 16 | 22.5 | 5 / 3 | 6.2 | 6.6 (median 5.9) | 0.183 | 4 of 20, 0 of 20 | 6, 1 | no decision: images too shallow |
| C67 | 59 / 24 | 22.6 | 11 / 6 | 6.3 | 7.6 (median 6.7) | 0.899 | 18 of 20, 2 of 20 | 18, 4 | no decision: images too shallow |
| C50 | 54 / 26 | 22.7 | 6 / 3 | 6.9 | 6.8 (median 5.9) | 0.006 | 6 of 20, 0 of 20 | 4, 0 | POINTER: above all moved clouds; needs unused images |
| C13 | 48 / 25 | 22.2 | 13 / 7 | 5.8 | 6.9 (median 6.1) | 0.923 | 19 of 20, 1 of 20 | 19, 3 | not there at the TESS brightness; fainter by 0.7 mag not excluded. Counts against it; open |
| C72 | 32 / 19 | 21.9 | 12 / 6 | 6.0 | 6.8 (median 5.6) | 0.106 | 20 of 20, 2 of 20 | 20, 11 | not there at the TESS brightness; fainter by 0.7 mag not excluded. Counts against it; open |
<!-- end -->
**Controls.** Known objects: JPL track seen from TESS, nine points with 12 arcsec errors, then the same blind search. K1 = (248835), V 21.55: found, S/N 8.5, p 0.006, 0.5 arcsec from the JPL track. K3 = (308379), V 21.7: found, S/N 10.7, p 0.006, 0.4 arcsec. K2 = (79360), V 21.6, only 11 usable images: the best place in its cloud is the right one (1 arcsec) but S/N 7.0 is below the highest moved cloud (7.4), so not found; its planted stars say the same (5 of 24). K3 was added after K2 had failed for lack of images.
**More planted stars for C19.** 100 further stars at r 22.61 (0.7 mag fainter than TESS gives), other orbits of the cloud, other places in the images: none lost. With the first 20: 0 of 120 lost, so under 3% at 95% confidence. C19 is false by the letter of F1.
**More planted stars for C16.** 80 further stars at r 21.65: 34 do not beat the highest moved cloud (13.1), 9 give no more than the best place of the true cloud (7.0). With the first 20: 42 of 100 lost by the letter of F1. **C16 stays open.** At the brightness TESS gives (r 20.95) all 20 planted stars are found with S/N 17.7 or more, so an object as bright as the TESS signal is not there. An earlier note of this session, that all fainter stars exceed the true cloud, rested on 20 stars and was too good; 9 of 80 do not.
**Empty places.** The 168 moved clouds of each signal are the empty places: by the way p is counted at most one of them can pass, and it would then also raise the limit. No separate set of ten empty tracks was run.

**C35 is there.** The blind search gives S/N 15.4 at the brightness of the TESS signal. Its light fixed a path that was pushed; 52 images of other weeks (33 to 63 days from mid-sector) then gave S/N 15.3 along it, highest of 224 moved copies 3.9. 142 images together: S/N 23.2, r 21.9, a 29.8 au, e 0.37, i 30.1, 18.95 au from the Sun. An independent fitting program puts one orbit through 12 normal places and the TESS track (chance 0.96). Doubts: sums of one ground telescope, made by one program; no single image reaches S/N 5; the lists of known objects are checked by another session. Details: `open/pred/C35.md`.

**C25 along its orbit** (Mt Lemmon and two TESS sectors): S/N 4.6 where 6 was asked, not passed; only 9 of 60 planted stars pass, so it decides nothing. `open/pred/C25_ztf.md`.

**C28 = DSO0004, passed control.** C28 is a known object: DSO0004 on SkyDex, a candidate comet reported by Frank Liao on 17 December 2026. This session did not know that while it worked. The spread-out light within 32 days gave an orbit; 42 fresh images 32 to 76 days away then showed it at the places pushed before: S/N 11.0, highest of 224 moved clouds 4.95, p 0.004. The test on two halves of the images within 32 days had not passed (3.7 where 4 was asked). A faint DECam source of 23 January 2021 lies 0.8 arcsec from the place given by the first images. Details: `open/pred/C28.md`.

**Mended on the way (same look):** the first version of the search used too few tracks and missed K1, whose S/N on the true path is 8.4; then it let a few noise peaks crowd out the rest. Both were mended on K1 only, with the results of C16 and C33 from the older versions already seen (no signal in either).
**How to read the columns.** "Found" asks for more than every moved cloud. The column after it asks for more than the best place in the true cloud: if every planted star gives more than that, nothing of this brightness is in the cloud. This second reading was added after C16 had been seen; the rule F1 itself speaks only of stars that go through the same search.
**p of 0.02 for C4 and C5** is not a pass (limit 0.01). With about 20 signals searched, 0.4 such values are expected by chance; two is not many. C4 has the brightness TESS gives (r 21.9), but its light allows many different orbits, so no useful places could be written for unused images.
**A real object raises its own neighbours.** For K3 the four highest moved clouds follow the same light as the object (over 80% of the weight at the same places). So p and "found" are on the strict side for a real object.
**C10** has 78 images of a few nights near the Galactic plane; leftovers of stars repeat from image to image, and the moved clouds reach S/N 18. It decides nothing.
**Doubts.** For the brightest signals the star mask may cover the object itself in the best images; planted stars do not show this loss. The images are those IRSA answered for; its search dropped many connections.
