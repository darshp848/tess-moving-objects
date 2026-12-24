import numpy as np,pandas as pd,glob,sys
def load(bs):
    R=[]
    for b in bs:
        L=np.load(f'm2/{b}.npy');d=pd.DataFrame(L,columns='sp ob fov ra dec ac pa V r delta phase rate sra sdec tt'.split());d['sp']=d.sp.astype(int)
        A=np.zeros((len(d),4),int);N=[];T=[];seen=np.zeros(len(d),bool)
        for f in glob.glob(f'm2/{b}/*.npz'):
            if 'tmp' in f:continue
            z=np.load(f);i=z['id'].astype(int);A[i]+=z['act'];seen[i]=True;N.append(z['near']);T.append(z['tid'])
        N=np.concatenate(N);T=np.concatenate(T);d[['nrow','nfov','nall','npage']]=A;d['seen']=seen
        s=np.hypot(N[:,1],N[:,2]);o=np.lexsort((s,N[:,0]));N,T,s=N[o],T[o],s[o]
        u,j=np.unique(N[:,0].astype(int),return_index=True)
        for c in('sep','dx','dy','g'):d[c]=np.nan
        d['tid']=np.int64(0);d.loc[u,'sep']=s[j];d.loc[u,'dx']=N[j,1];d.loc[u,'dy']=N[j,2];d.loc[u,'g']=N[j,3];d.loc[u,'tid']=T[j]
        # control: detections 3-10 arcsec away (mostly stars), density per sq arcsec
        d['nbg']=np.bincount(N[s>3][:,0].astype(int),minlength=len(d));d['b']=b;R.append(d)
    d=pd.concat(R,ignore_index=True)
    k=pd.read_csv('/home/user/tess-moving-objects/gaia/c/KNOWN-OBJECTS.csv');d=d.merge(k[['spkid','full_name','kind','class','H']],left_on='sp',right_on='spkid').drop(columns='spkid')
    d['obs']=d.nfov>0
    d['err']=np.hypot(d.sra,d.sdec);d['good']=(d.sra>=0)&(d.err<1.0)      # 3-sigma JPL errors
    d['tol']=np.where(d.good,.45+d.err,0)
    d['G']=21-d.g/64;d['det']=d.obs&(d.sep<d.tol)&((d.G-d.V).abs()<2.5)
    d['pch']=1-np.exp(-d.nbg/(np.pi*91)*np.pi*d.tol**2)      # chance of an unrelated detection inside tol
    return d
