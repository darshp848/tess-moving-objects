import json,numpy as np,orbit as O; from astropy.time import Time; from datetime import datetime,timezone
R='/home/user/tess-moving-objects/results/followup/'; J=json.load(open(R+'peak3_final.json')); x=np.array(J['orbit']['barycentric_icrf_state_au_auday']); C=np.array(J['orbit']['covariance'])
u='2025-06-01T03:22:38.090'; jd,OB=O.setup(Time([u]).mjd); p=O.pred(x,jd,OB)[0]; Z=np.array([O.pred(z,jd,OB)[0] for z in np.random.default_rng(5).multivariate_normal(x,C,200)]); c=np.cos(np.radians(p[1])); s=(Z[:,0].std()*c*3600,Z[:,1].std()*3600); rho=np.corrcoef(Z[:,0],Z[:,1])[0,1]
a=(204.161369,20.273472); print(p,s,rho)
t=datetime.now(timezone.utc).strftime('%H:%M:%S'); open(R+'peak3_prediction_2025_own.md','w').write(f"""# Peak 3, image of 1 June 2025: prediction from the final 11-image orbit

Written 24 December 2026, {t} UTC, before the pixels were opened by the author of this note (only the two notes about the image were read).

- Image: c4d_250601_032153, r, 90 s, exposure 1392531, chip S19 (extension 18). Middle 2025-06-01 03:22:38.09 UTC.
- Orbit: `peak3_final.json` (11 DECam images, 2017 to 2024), seen from W84.
- **Predicted: RA {p[0]:.7f}, Dec +{p[1]:.7f}. One sigma {s[0]:.3f}" E x {s[1]:.3f}" N, correlation {rho:.2f}.**
- The prediction in `peak3_prediction_2025.md` lies {(a[0]-p[0])*c*3600:+.3f}" E, {(a[1]-p[1])*3600:+.3f}" N of this one.
- Rule: the one in `peak3_prediction_2025.md`, unchanged and around the place given there. Expected r about 22.3.
- Extra checks, set now: measured minus predicted, divided by the errors of both, should be below 3 per axis. "Star-like": width within 25% of the stars. The other-night check uses the S/N in a star-shaped filter at the measured place, at most 0.5" away. The limit is measured with copies added near the place. 50 shifted places at the same distance from the chip edge.
""")
