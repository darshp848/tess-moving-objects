from r7 import *
NN=[pickle.load(open(D11+f'r7_glow_{s}.pkl','rb')) for s in sys.argv[1].split(',')]; r=test(NN,'JOINT '+sys.argv[1]); 
if len(NN)>1:
    for k in range(len(NN)): test(NN[:k]+NN[k+1:],'  without '+sys.argv[1].split(',')[k])
