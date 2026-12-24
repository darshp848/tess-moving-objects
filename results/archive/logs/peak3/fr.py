import smoka,re,requests
U='https://smoka.nao.ac.jp/HSCsearch'
def ask(fid,mode,asc,date):
    d=[('object',''),('resolver','NONE'),('coordsys','Equatorial'),('equinox','J2000'),('fieldofview','auto'),('RadOrRec','radius'),('longitudeC',''),('latitudeC',''),('radius','10.0'),('longitudeF',''),('longitudeT',''),('latitudeF',''),('latitudeT',''),('date_obs',date),('exptime',''),('observer',''),('prop_id',''),('frameid',''),('exp_id',fid),('dataset',''),('asciitable',asc),('frameorshot',mode),('action','Search'),('obs_mod','IMAG'),('data_typ','OBJECT'),('bandwidth_type','FILTER')]+[('band',b) for b in ['HSC-g']]+[('obs_cat','Science Observation'),('instruments','HSC'),('seeing','ALL'),('elongation','ALL'),('limitingMag','ALL'),('skyLevel','ALL'),('calib_typ','ALL')]+[('dispcol',c) for c in 'FRAMEID DATE_OBS OBJECT FILTER RA2000 DEC2000 UT_START EXPTIME EXP_ID'.split()]
    return smoka.S.post(U,data=d,timeout=(15,120)).text
t=ask('HSCE00136502','Frame','Ascii','2018-01-11'); L=[l for l in t.split('\n') if l.startswith('HSCA')]; print(len(L)); print('\n'.join(L[:6]))
t=ask('HSCE00136502','Shot','Table','2018-01-11'); open('tab.html','w').write(t); 
print(re.findall(r'(?:href|src|action)="?([^" >]+)',t)[:60])
