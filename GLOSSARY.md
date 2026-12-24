# Words used in this project, in plain language

## Objects and where they are
- **au** (astronomical unit): the distance from the Earth to the Sun, about 150 million km.
- **Orbit**: the path an object follows around the Sun.
- **Perihelion / q**: the point of the orbit closest to the Sun, and its distance.
- **Semi-major axis (a)**: half the long width of an oval orbit; a measure of the orbit's size. It is not where the object is today.
- **Eccentricity (e)**: how stretched the orbit is. 0 is a circle; near 1 is very long and thin.
- **Inclination (i)**: how far the orbit is tilted from the plane the planets move in.
- **Centaur**: an icy body whose orbit lies between those of Jupiter (5 au) and Neptune (30 au).
- **TNO** (trans-Neptunian object): an icy body that orbits mostly beyond Neptune.
- **Main-belt asteroid**: a rock orbiting between Mars and Jupiter. There are very many, so they can be mistaken for something else.
- **Jupiter Trojan**: an asteroid sharing Jupiter's orbit. **Hilda**: an asteroid a bit inside it that circles the Sun three times for Jupiter's two.
- **Makemake, Bienor, Chiron, Chariklo**: already known objects, used to test that a search finds what it should.
- **Designation**: the official name a confirmed object gets, such as 2010 RJ226. The year in it is when it was first reported as new, or the year of the earliest sighting used.
- **MPC** (Minor Planet Center): the international office that records asteroid and icy-body sightings. **JPL Horizons**: NASA's service that computes where a known object is at any time.

## The sky
- **Ecliptic**: the line on the sky along which the Sun and planets appear to move. **Ecliptic latitude**: how far from that line.
- **Declination**: how far north or south on the sky, like latitude on Earth.
- **Milky Way / Galactic plane**: the band of the sky crowded with stars. **Galactic latitude**: how far from that band.
- **Opposition**: when an object is on the far side of the Earth from the Sun. **Elongation**: the angle on the sky between the object and the Sun (180 degrees at opposition).
- **Arcsecond (arcsec)**: 1/3600 of a degree. A coin seen from 5 km.
- **Parallax**: the apparent shift of a nearby thing because the viewer moved.
- **Stationary point**: the date on which a moving object seems to stand still and turn back, because of the Earth's own motion.

## Brightness
- **Magnitude**: a brightness scale where **bigger means fainter**. Each step of 5 is 100 times fainter. **V, r, G, T** are magnitudes through different colour filters (general visual, red, Gaia's, TESS's).
- **H**: the brightness an object would have at a standard distance; a stand-in for size. **Albedo**: the share of light a surface reflects.

## Telescopes and data
- **TESS**: a NASA space telescope that photographs large areas of sky again and again. One pixel covers 21 arcsec.
- **Sector**: one stretch of about 27 days during which TESS points the same way.
- **Camera, CCD**: TESS has 4 cameras, each with 4 light-sensing chips (CCDs). One chip for one sector is a **field** here.
- **FFI** (full-frame image): one complete TESS picture.
- **Gaia**: a European space telescope that measured star positions, 2014 to 2025. **DR4**: its fourth public data release (December 2026).
- **On-board detection log**: a list of nearly everything Gaia's on-board computer noticed, including things that match no known star.
- **Transit** (Gaia): one passage of an object across the camera.
- **Pan-STARRS1, ZTF, DECam, CFHT, SkyMapper, Rubin**: telescopes or surveys on the ground whose old pictures can be used to check a find.
- **Archive**: the public store of past pictures.

## The search method
- **Shift and stack**: an object too faint to see in one picture moves between pictures. Shift each picture to follow a guessed motion, then add them; if the guess is right the object appears.
- **Track**: one guessed path across the pictures.
- **Blind search**: a search that is not told where anything is.
- **Star subtraction**: removing the light of fixed stars so that moving things remain.
- **S/N** (signal to noise): how strong a signal is compared with random flicker. **z** is this project's version of it, compared with nearby random tracks.
- **Threshold**: the S/N a signal must reach to be kept.
- **Injection**: adding an artificial object to the real pictures to see whether the search finds it.
- **Recovery / completeness**: the share of injected (or known) objects the search finds. "50% at magnitude 21.8" means half of the objects that faint are found.
- **Reversed-track test**: search again with impossible backwards motions. Whatever turns up is false, which shows how often chance produces a signal.
- **Control sky**: data deliberately scrambled so it can hold no real object, used the same way.
- **Peak**: a signal above the threshold in one month. **Linked candidate**: peaks in two months that fit one orbit. **Confirmed**: also seen by another telescope where predicted.
- **False positive**: a signal that is not a real object.
- **Crosstalk**: a faint electronic ghost of a bright source elsewhere on the chip. **Scattered light**: glare from the Earth or Moon inside the camera.

## Writing
- **arXiv, Zenodo, skydex**: websites where researchers post work before, or without, review by other experts.

## Added 10:07 UTC
- **Retrograde (backward) orbit**: going round the Sun the opposite way to the planets. Rare.
- **Prior**: what a calculation assumes before looking at the data. When the data cannot settle something, the answer mostly repeats the assumption.
- **Orbit fit**: finding which orbit best matches the sightings.
- **Linker**: the program that decides which separate sightings belong to one object.
- **Detection probability**: the chance that a camera records an object of a given brightness on one pass.
- **Crowded field**: a patch of sky so full of stars that images overlap.
- **Stellar occultation**: a star blinks out for a moment because an object passes in front of it. The blink shows the object is there, even if far too faint to photograph.
- **RECON, OASES, TAOS II**: three projects that watch for occultations with small or medium telescopes.
- **Data Preview (Rubin)**: an early sample of Rubin's data, open only to people with **data rights** (mainly US and Chilean scientists and students).
- **Difference image**: a picture with an earlier picture of the same sky taken away, so that only changes remain.
- **Preprint**: a paper posted before other experts have reviewed it.
- **Magnitude limit at 50% (V50)**: the brightness at which a search finds half of the objects.

## Added 11:50 UTC
- **DECam**: a large camera on a 4 m telescope in Chile. Its old pictures are public.
- **CFHT**: a 3.6 m telescope in Hawaii.
- **g, r, i, z, u**: colour filters, from blue (u, g) through red (r) to near infrared (i, z).
- **Arc**: the span of time over which an object has been seen. Longer arcs give better orbits.
- **Astrometry**: measuring exactly where on the sky something is.
- **Stack**: several pictures added together to bring out faint things.
- **State vector**: an object's position and speed at one moment; enough to work out its whole orbit.
- **Precovery**: finding an object in pictures taken before anyone knew about it.
- **Confirmed from the ground** (this project's phrase): seen on one orbit in pictures from another telescope. It is not an official discovery.

## Added for the final reports
- **Heliocentric**: measured from the Sun. **Barycentric**: measured from the balance point of the whole solar system. For far-off orbits the two give slightly different numbers.
- **T (TESS magnitude)** and **V - T**: how bright an object looks to TESS, and how that differs from ordinary visual brightness. It depends on the object's color.
- **Visit** (Gaia report): sightings close together in time, within about half a day.
- **Control sky** (Gaia report): the same search with Gaia's own path deliberately turned, so that every "find" must be false.
