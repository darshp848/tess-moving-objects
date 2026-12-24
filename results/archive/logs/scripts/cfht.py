import requests,csv,io,sys
for i in range(3):
    q=f"SELECT o.observationID,p.productID,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure,p.calibrationLevel,p.dataRelease,p.publisherID FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE o.collection='CFHT' AND o.observationID IN ({','.join(repr(x) for x in sys.argv[1:])})"
    try: r=requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync',params=dict(LANG='ADQL',FORMAT='csv',QUERY=q),timeout=(15,30)); print(r.text[:4000]); break
    except Exception as e: print(type(e).__name__)
