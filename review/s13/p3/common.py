"""p3: the same programs as for p1 and p2 (parent directory), with the p3 image list and its own download and output folders."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE + '..')
import fetch
fetch.D = '/home/user/work-r/s13/p3/dl/'
OUT = '/home/user/work-r/s13/p3/out/'
# object, exposure name, filter, expnum, CCD, viewer layer, rounded RA, Dec (rules.txt; CCDs from the viewer's exposure list)
fetch.IMAGES = [('p3', 'c4d_190601_074252', 'g', 860520, 'S18', 'ls-dr10', 289.2839, -39.3556), ('p3', 'c4d_190607_075633', 'g', 863154, 'N16', 'ls-dr10', 289.1278, -39.4200),
                ('p3', 'c4d_190731_023052', 'r', 880890, 'S31', 'ls-dr10', 287.3644, -39.7472), ('p3', 'c4d_220629_093412', 'g', 1110634, 'S25', 'ls-dr11', 302.2817, -39.9167),
                ('p3', 'c4d_221009_024630', 'z', 1139789, 'N31', 'ls-dr11', 299.8394, -39.9283), ('p3', 'c4d_221009_024828', 'z', 1139790, 'S26', 'ls-dr11', 299.8394, -39.9283)]
import measure, empty_check
measure.OUT = OUT; empty_check.OUT = OUT
