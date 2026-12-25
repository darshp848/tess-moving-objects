"""Added after the reviewer's report: A14, main test for named sets of new images. a14_variants.py"""
import sys, json; sys.argv = ['x', 'A14']; from link import *; from multiprocessing import Pool
st = np.array([p['stn'] for p in P]); ps = st == 'F51'; u = np.array([p['image'] == '2570633p' for p in P]); z = st == 'I41'; g = st == 'G96'; n12 = ps & (YR < 2013); n13 = ps & (YR > 2013)
V = {'reported + 2012/2013 Pan-STARRS only': old | ps, 'reported + 2013 only': old | n13, 'reported + 2012 only': old | n12, 'reported + all late, no Pan-STARRS': old | u | z | g, 'reported + ZTF + Mt Lemmon, no Pan-STARRS, no u': old | z | g, 'reported + u only': old | u, 'reported + ZTF only': old | z, 'reported + Mt Lemmon only': old | g, 'all but ZTF': old | ps | u | g, 'all but ZTF and u': old | ps | g}
if __name__ == '__main__':
    with Pool(3) as p: Q = p.starmap(region, [(k, early) for k in V.values()], chunksize=1)
    for n, q in zip(V, Q): print('%-50s long %.2f ends %s short %.2f best %s chi2 %.1f -> %.1f zero inside %s' % (n, q['long']['half_length'], q['long']['true_chi2_excess_at_both_ends'], q['short']['half_length'], q['best_shift'], q['chi2_no_shift'], q['chi2_best'], q['zero_inside']))
    json.dump(dict(zip(V, Q)), open('second/a14_variants.json', 'w'), indent=1)
