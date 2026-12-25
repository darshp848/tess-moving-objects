import sys,json,os; from targets import T
W=sys.argv[1]
for o,n,b,c,r,d in T:
    f=f"{W}/out/{n}.json"
    if not os.path.exists(f): continue
    q=json.load(open(f)); print(o,n[4:],b,q["ccd"],"fwhm",q["fwhm_as"],"m5 %.2f"%q["m5"],"tie",q["ntie"],q["tie_rms_as"],"bl",round(q["blank_mean_over_sig"],2),"nzp",q["nzp"]); 
    if "ra" in q:
        print("    sn %.1f/%.1f"%(q["sn"],q["sn_planted"]),"ra",q["ra"],q["dec"],"+-",q["err_as"],"off",[round(p["off"],2) for p in q["peaks"]],[round(p["sn"],1) for p in q["peaks"]],"mag",q["mag"],q["mag_err"],"w",q["width"],q["width_stars"],q["width_planted"],"chi",round(q["chi2n"],2),[round(v,2) for v in q["chi2n_planted"]],"mask",q["masked_core"],q["masked_box"],q["dq_values"],"edge",round(q["edge_px"]),"nb",q["neighbours"],"nsc",q["nsc_near"])
        for e in q["empty"]: print("      ",e)
