"""Session G: at each measured place of p1, the S/N within 0.6 arcsec in every listed DECam image (other nights should be empty). Saves a picture strip."""
import sys, json
sys.path.insert(0, '../code_e'); sys.path.insert(0, '/root/work/fu13/b/tools/b')
import pix; pix.D = '/root/work/g_p1/img/'
for im, ra, de in [('c4d_180713_035806', 290.010837, -38.829492), ('c4d_190606_084903', 293.816377, -38.594054), ('c4d_191005_015224', 291.303485, -38.660053), ('c4d_221009_024630', 299.402531, -38.407480)]:
    print(im, ra, de, flush=True); R = pix.look(ra, de, im, f'/root/work/g_p1/look_{im}.png'); o = [r[3] for r in R if not r[2] and r[4] < .2 and r[0][4:10] != im[4:10]]; print('   other nights: %d images, highest S/N %.1f' % (len(o), max(o) if o else float('nan')), flush=True)
