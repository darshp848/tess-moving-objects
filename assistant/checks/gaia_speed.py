"""Sky speed of an object as Gaia sees it: parallax part (from the Earth-like orbit) and the object's own part."""
import math
k = 206265 * 3600 / 1.495978707e8          # arcsec per hour for 1 km/s seen from 1 au
for r in (5.5, 10, 20, 30):
    own = 29.78 / math.sqrt(r) * k / r
    f = lambda deg: 29.78 * k / r * abs(math.cos(math.radians(deg)))
    print(f'{r:5.1f} au: parallax part {f(0):.1f} toward or away from the Sun, {f(45):.1f} at 45 or 135 deg from the Sun, {f(90):.1f} at 90 deg; own motion up to {own:.1f} arcsec/h')
