# Outside programs

*Read from the repositories or package pages on 24 December 2026. "Run only" means that nothing was copied into our files.*

| Name | Address | Commit or version | License | What we use | Credit |
|---|---|---|---|---|---|
| KBMOD | github.com/dirac-institute/kbmod | `127d0ab` | BSD 2-Clause | search benchmark | Whidden et al. 2019; Smotherman et al. 2021 |
| find_orb, with lunar, sat_code, jpl_eph | github.com/Bill-Gray | `dc55f7c`, `110ab53`, `2814ea0`, `a73f25e` | GPL (see each LICENSE) | orbit benchmark, separate program | Bill Gray, Project Pluto |
| tess-trans-neptune-recoveries | github.com/oklo/tess-trans-neptune-recoveries | `54855df` | none seen | read; run only | repository owner `oklo` |
| tess-tno-shift-stack | github.com/gastonheinz/tess-tno-shift-stack | `4842ceb` | none seen | read; run only | Gastón Heinz |
| layup | github.com/Smithsonian/layup, PyPI | 1.1.0 | MIT | orbit benchmark; `bench/orbits/outside_check.py` calls it | M. Holman and others |
| ASSIST, REBOUND | PyPI, inside layup | as installed by layup | GPL-3 | used by layup only; nothing copied | Holman et al. 2023; Rein & Liu 2012 |
| JPL Horizons, JPL Small-Body Database | ssd.jpl.nasa.gov | asked 24 December 2026 | public service | outside answer | NASA/JPL |
| Observation lists | data.minorplanetcenter.net | asked 24 December 2026 | public service | positions of known objects | Minor Planet Center and the observers |
| SExtractor | conda-forge, github.com/astromatic/sextractor | 2.29.0 | GPL-3 | positions benchmark, separate program; `bench/positions/outside.py` calls it | Bertin & Arnouts 1996 |
| PSFEx | conda-forge, github.com/astromatic/psfex | 3.24.2 | GPL-3 | the same | Bertin 2011 |
| SCAMP | conda-forge, github.com/astromatic/scamp | 2.15.0 | GPL-3 | the same | Bertin 2006 |
| Legacy Surveys viewer, DR10 lists | legacysurvey.org | read 24 December 2026 | public service | single camera chips | Dey et al. 2019 |
| Gaia DR3 | gea.esac.esa.int | read 24 December 2026 | public service | star places | ESA/Gaia/DPAC |
| TESSreduce | github.com/CheerfulUser/TESSreduce, PyPI | 2.0.0 | MIT | star removal benchmark; run only | Ridden-Harper et al. |
| TGLC | PyPI `tglc` | 0.8.1 | MIT | star removal benchmark; taken over for second looks: `bench/stars/star_model.py` uses its method, constants and strap map, with the MIT notice in the file | Han & Brandt 2023 |
| pybind11, Eigen | PyPI and the commit KBMOD names | 3.1.0; as named | BSD-3; MPL-2 | to build KBMOD | their authors |
| `tools/scene.py` | our branch `tools-1` | as of 23:13 UTC | ours, with parts after macrogrants/skydex (MIT) | compared | see `tools/THIRD-PARTY.md` there |
