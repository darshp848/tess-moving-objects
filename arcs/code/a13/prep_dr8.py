"""prep.py with the DR8 north layer of the Legacy viewer (it serves chips that DR9 to DR11 refuse). usage: prep_dr8.py OBJ ID ..."""
import sys, os; d = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, d)
t = open(d+'/prep.py').read().replace("('ls-dr11', 'ls-dr10', 'ls-dr9')", "('ls-dr8-north',)"); assert 'ls-dr8-north' in t and 'gea.esac' not in t; exec(compile(t, d+'/prep.py', 'exec'))
