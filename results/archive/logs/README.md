# Logs and small scripts behind the archive hunt

Session A, 24 December 2026. Copied here as they were on the machine, so that every stated number can be traced. Many are first tries, failed runs or runs that were replaced. **Do not quote a number from a log. The final numbers are in `ARCHIVE-HUNT.md` and `results/followup/*_single_nights.md`.**

| Files | What they are |
|---|---|
| `st*`, `sf*`, `sg*`, `z17`, `z4`, `zf17`, `n4_*`, `n17_*` | Measuring the Pan-STARRS, SDSS and ZTF nights with the first method |
| `ps1det*`, `getstk`, `df4_*` | Pan-STARRS data lists; peak 4 with stars subtracted (second method) |
| `lco4`, `lcoget`, `lcopl` | Las Cumbres series of peak 4 (first run and repaired run are in one log, in order) |
| `i1` to `i5`, `h1` to `h4`, `ls11_*`, `cfht` | DECam images, sky data and header checks |
| `ing*`, `koa*`, `space*`, `spz*`, `sup*`, `smoka*`, `rubin`, `nsc*`, `ztflist` | Archive lists: La Palma, Keck, Hubble, Spitzer, Subaru, Kiso, Rubin alerts, NOIRLab catalogue, ZTF |
| `sky_*`, `skyp4`, `sbid*`, `others_*`, `itf*` | Known-object checks. The first SkyBoT logs hold a wrong answer (2022 UD86); `sky_*` are the repeated ones |
| `peak3/` | Everything the helper for peak 3 ran, failed tries included |
| `check_ps1/` | Output of the independent check of the Pan-STARRS nights |
| `scripts/` | Short one-time scripts that are not in `tools/archive/` |

Not stored: the images. Their names are in the result files (`s17_ps1_nights.json`, `p4_ps1_nights.json`, `*_positions.json`, `peak3/RESULTS.md`). Pan-STARRS warps came from the STScI image service, ZTF images from IRSA, DECam images from the NOIRLab copies on branch `archive-files` and from CADC, Las Cumbres images from its public archive, SDSS data from the SDSS tables. The three ZTF programs used (`arc.py`, `archives.py`, `ztf_stack.py`) are on branch `survey-b`.
