import json,sys
for f in sys.argv[1:]:
    q=json.load(open(f)); print(q["object"],"chi2",q["chi2"],q["dof"],round(q["chance"],3),"epoch",q["epoch_jd_tdb"],"starts",q["starts"]); print("  ",q["elements"])
    for r in q["residuals"]: print("   ",r["name"],r["band"],r["dra"],r["ddec"],r["err"])
    for r in q["leave_one_night"]: print("   L",r)
    print("   F",q["fixed_distance_chi2"])
