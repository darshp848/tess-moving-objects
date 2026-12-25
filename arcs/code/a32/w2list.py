"""A32: all CFHT MegaCam exposures whose footprint holds one fixed sky place (other nights), and all of 2003-2008 along the path."""
import sys, urllib.request, urllib.parse, csv, io, json
def q(s):
    b=urllib.parse.urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=s)).encode()
    return list(csv.DictReader(io.StringIO(urllib.request.urlopen('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync',b,timeout=95).read().decode())))
C="select p.productID, p.energy_bandpassName, p.time_bounds_lower, p.time_exposure, o.target_name, o.proposal_id, p.dataRelease, o.instrument_name from caom2.Plane p join caom2.Observation o on o.obsID=p.obsID where o.collection='CFHT' and o.instrument_name in ('MegaPrime','CFH12K')"
if __name__=='__main__':
    ra,de,out=sys.argv[1:4]
    r=[x for x in q(C+f" and contains(point('ICRS',{ra},{de}),p.position_bounds)=1") if x['productID'][-1]=='p']
    r.sort(key=lambda x:x['time_bounds_lower']); json.dump(r,open(out,'w'),indent=0)
    from astropy.time import Time
    for x in r: print(x['productID'],Time(float(x['time_bounds_lower']),format='mjd').isot[:19],x['energy_bandpassName'],x['time_exposure'][:6],x['target_name'],x['instrument_name'])
