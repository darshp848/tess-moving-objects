import requests,sys
# CADC SSOIS by elements (read-only query)
E={'p4':(39.1917174,0.1033467,16.8021836,335.6238153,122.9517814,343.8386464,2458828.434),'s17':(33.1213,0.360831,38.792531,218.502856,105.111058,24.291217,2458777.063)}
n=sys.argv[1]; a,e,i,O,w,M,t=E[n]
print(requests.get('https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/ssois/').text[:200])
