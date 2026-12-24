import json, numpy as np
o = json.load(open('step4_joint.json')); cz = np.array(o['chance_z'])
if 'found_020' in o:
    ctl = f"Controls injected into both sectors: {o['found_020']} of 10 found at 0.20 e/s, {o['found_015']} of 10 at 0.15 e/s (joint numbers {min(i['z_joint'] for i in o['injections'] if i['flux']==0.20):.1f} to {max(i['z_joint'] for i in o['injections'] if i['flux']==0.20):.1f} and {min(i['z_joint'] for i in o['injections'] if i['flux']==0.15):.1f} to {max(i['z_joint'] for i in o['injections'] if i['flux']==0.15):.1f})."
    if o['found_020'] >= 8: concl = "By the rule: **not there at 0.20 e/s** (0.24 in injected units is what r^-4 fading predicts, so that law is now ruled out too, if the orbit is right)."
    else: concl = "By the rule the controls at 0.20 e/s were not found often enough (8 of 10 needed), so the joint test adds no firm limit beyond the single sectors."
else:
    ctl = "The control step ran out of memory and is not reported."; concl = "So the joint test adds a null without a measured depth."
txt = (f"largest joint number {o['z_joint']:.2f} (S100 {o['z100']:.1f}, S101 {o['z101']:.1f} on the same orbit; common flux {o['flux']:.2f} e/s); {100*np.mean(cz >= o['z_joint']):.0f}% of 200 chance copies reach it, and {int((cz >= 5).sum())} of 200 reach 5. Not found. " + ctl + " " + concl + " (The control step was run a second time, one sector at a time, after the full run was stopped by the memory limit; target and chance numbers are from the full run.)")
s = open('/home/user/tess-moving-objects/REVIEW-S11-FABLE.md').read()
assert 'JOINT_PLACEHOLDER' in s; s = s.replace('JOINT_PLACEHOLDER', txt)
open('/home/user/tess-moving-objects/REVIEW-S11-FABLE.md', 'w').write(s); print(txt)
