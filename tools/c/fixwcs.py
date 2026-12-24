"""Corrected version of search/load.py get_wcs (see FINDING-WCS.md). Not used by the pipeline; for the lead to take."""
from astropy.io import fits
from astropy.wcs import WCS, Sip


def get_wcs(meta):
    w = WCS(fits.Header.fromstring(meta["wcs"], sep="\n")).celestial
    w.wcs.crpix[0] -= 44
    s = w.sip
    w.sip = Sip(s.a, s.b, s.ap, s.bp, w.wcs.crpix)      # astropy keeps a second reference pixel for the distortion
    return w
