"""Maps of the stacked flux at the mapped places of Neptune (S70, output D) and Uranus (S42, output A)."""
from common import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(4, 3, figsize=(9, 7.2), sharex=True, sharey=True, layout='constrained')
for col0, (tag, ccd, outs, n) in enumerate((('NEP70', 1, 'ABC', 'Neptune, S70 cam 1 CCD 1, sits in output D'), ('URA42', 2, 'BCD', 'Uranus, S42 cam 4 CCD 2, sits in output A'))):
    J = {(r['ccd'], r['output'], r['orient']): r for r in json.loads((HERE / f'cross_{tag}.json').read_text())['tracks']}
    for i, ori in enumerate(('copied', 'mirrored')):
        for k, o in enumerate(outs):
            a = ax[2 * col0 + i, k]; z = np.load(D / f"map_{tag}_{ccd}{'ABCD'.index(o)}{ori[0]}.npy"); im = a.imshow(z, origin='lower', extent=(-40.5, 40.5, -20.5, 20.5), cmap='RdBu_r', vmin=-12, vmax=12, aspect='auto'); r = J[ccd, o, ori]
            a.set_title(f"output {o}, {ori}: S/N {r['z_at_0']:.0f}, {r['coef_at_0']:.1e}", fontsize=8)
            if k == 0: a.set_ylabel(('Neptune' if col0 == 0 else 'Uranus') + '\nrow offset', fontsize=8)
for a in ax[3]: a.set_xlabel('readout index offset (px)', fontsize=8)
fig.colorbar(im, ax=ax, label='S/N', shrink=.6); fig.suptitle('Copies of a planet in the other outputs of its own CCD: same row, same readout index, never mirrored', fontsize=10); fig.savefig(HERE / 'cross.png', dpi=80)
