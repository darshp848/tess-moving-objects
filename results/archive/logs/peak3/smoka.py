"""SMOKA HSC list (open search page) around peak 3's path"""
import requests,sys,time,json
S=requests.Session(); S.headers['User-Agent']='generic-client/1.0'
def ask(ra1,ra2,d1,d2,date,mode='Shot',url='https://smoka.nao.ac.jp/HSCsearch',inst='HSC',**k):
    bands="EB-gri HSC-Y HSC-g HSC-i HSC-i2 HSC-r HSC-r2 HSC-z NB0387 NB0391 NB0395 NB0400 NB0430 NB0468 NB0497 NB0506 NB0515 NB0527 NB0656 NB0718 NB0816 NB0872 NB0921 NB0926 NB0973 NB1010 IB0945 SH".split()
    d=[('object',''),('resolver','NONE'),('coordsys','Equatorial'),('equinox','J2000'),('fieldofview','auto'),('RadOrRec','rectangle'),('longitudeC',''),('latitudeC',''),('radius','10.0'),('longitudeF',str(ra1)),('longitudeT',str(ra2)),('latitudeF',str(d1)),('latitudeT',str(d2)),('date_obs',date),('exptime',''),('observer',''),('prop_id',''),('frameid',''),('exp_id',''),('dataset',''),('asciitable','Ascii'),('frameorshot',mode),('action','Search'),('obs_mod','IMAG'),('data_typ','OBJECT'),('bandwidth_type','FILTER')]+[('band',b) for b in bands]+[('obs_cat','Science Observation'),('obs_cat','Engineering Observation'),('instruments',inst),('seeing','ALL'),('elongation','ALL'),('limitingMag','ALL'),('skyLevel','ALL'),('calib_typ','ALL')]+[('dispcol',c) for c in 'FRAMEID DATE_OBS DATA_TYPE OBJECT FILTER RA2000 DEC2000 UT_START EXPTIME EXP_ID PSF_SIGMA LIM_MAG'.split()]
    return S.post(url,data=d,timeout=(15,120))
if __name__=='__main__':
    r=ask(190,210,17,27,sys.argv[1] if len(sys.argv)>1 else '2018-01-11'); print(r.status_code,len(r.text)); open('smoka.txt','w').write(r.text); print(r.text[:4000])
