/* Track geometry, noise sample and refinement of stack.py in C (search/fast.py). Same formulas in double precision, same order of steps. */
#include "stack.c"
typedef struct { int T; const double*dt,*Rn,*Re,*Rq,*co,*R0,*n,*e,*q; double GM; } Geo;   /* co: 10 x 2 */
/* path offsets of one track at the tile's times, as geom.Tile.paths */
static void path1(const Geo*g,double dl,double va,double vb,double*X,double*Y){
  double P0[3],r2=0,pn=0,pe=0,pq=0; for(int i=0;i<3;i++){ P0[i]=g->R0[i]+dl*g->n[i]; r2+=P0[i]*P0[i]; pn+=P0[i]*g->n[i]; pe+=P0[i]*g->e[i]; pq+=P0[i]*g->q[i]; }
  double u=.5*g->GM/(r2*sqrt(r2)); const double*c=g->co; double cx[10],cy[10]; for(int i=0;i<10;i++){cx[i]=c[2*i];cy[i]=c[2*i+1];}
  for(int k=0;k<g->T;k++){ double t=g->dt[k],s=1-u*t*t,z=100/(pn*s-g->Rn[k]),a=(pe*s-g->Re[k]+va*t)*z,b=(pq*s-g->Rq[k]+vb*t)*z;
    X[k]=cx[0]+a*(cx[1]+a*(cx[3]+a*cx[6])+b*(cx[4]+a*cx[7]+b*cx[8]))+b*(cx[2]+b*(cx[5]+b*cx[9]));
    Y[k]=cy[0]+a*(cy[1]+a*(cy[3]+a*cy[6])+b*(cy[4]+a*cy[7]+b*cy[8]))+b*(cy[2]+b*(cy[5]+b*cy[9])); } }
void paths_f(const Geo*g,int m,const double*dl,const double*va,const double*vb,int sign,const double*ox,const double*oy,float*px,float*py){
  double X[4096],Y[4096]; for(int j=0;j<m;j++){ path1(g,dl[j],va[j],vb[j],X,Y); float*a=px+(long)j*g->T,*b=py+(long)j*g->T; for(int k=0;k<g->T;k++){ a[k]=sign*X[k]+ox[j]; b[k]=sign*Y[k]+oy[j]; } } }
/* the sums of direct(), bin by bin instead of track by track: neighbouring reads stay in the same frame. Totals over all segments only. */
void direct_t(const i8*N,const i8*D,int SZ,int T,int m,const float*px,const float*py,float un,float ud,float*a,float*b){
  float*x=aligned_alloc(64,(4L*m+63)/64*64),*y=aligned_alloc(64,(4L*m+63)/64*64); memset(a,0,4L*m); memset(b,0,4L*m); const int B=64;
  for(int k0=0;k0<T;k0+=B){ int k1=k0+B<T?k0+B:T; static __thread float tx[64*16384],ty[64*16384]; for(int j=0;j<m;j++) for(int k=k0;k<k1;k++){ tx[(long)(k-k0)*m+j]=px[(long)j*T+k]; ty[(long)(k-k0)*m+j]=py[(long)j*T+k]; }
    for(int k=k0;k<k1;k++){ const float*X=tx+(long)(k-k0)*m,*Y=ty+(long)(k-k0)*m; const i8*n=N+(long)k*SZ*SZ,*d=D+(long)k*SZ*SZ;
      for(int j=0;j<m;j++){ int ix=floorf(X[j]),iy=floorf(Y[j]); if(ix<0||iy<0||ix>=SZ-1||iy>=SZ-1) continue; float u=X[j]-ix,v=Y[j]-iy; long o=(long)iy*SZ+ix; const i8*p=n+o,*q=d+o;
        a[j]+=((1-v)*((1-u)*p[0]+u*p[1])+v*((1-u)*p[SZ]+u*p[SZ+1]))/un; b[j]+=((1-v)*((1-u)*q[0]+u*q[1])+v*((1-u)*q[SZ]+u*q[SZ+1]))/ud; } } }
  free(x); free(y); }
typedef struct { double pxrad,J[4],dlo,dhi,rlo,rhi,dv; const double*rg,*ro; int nr; } Ref;    /* reflex table: rg log distance, ro (nr,4) e0,n0,ve,vn; J row-major detector x (e,n) */
static void reflex(const Ref*f,double x,double*o){ const double*g=f->rg; int n=f->nr; if(x<=g[0]){memcpy(o,f->ro,32);return;} if(x>=g[n-1]){memcpy(o,f->ro+4*(n-1),32);return;}
  int i=(int)((x-g[0])/(g[1]-g[0])); if(i>n-2)i=n-2; while(i>0&&g[i]>x)i--; while(i<n-2&&g[i+1]<=x)i++; double w=(x-g[i])/(g[i+1]-g[i]); for(int k=0;k<4;k++) o[k]=f->ro[4*i+k]+w*(f->ro[4*i+4+k]-f->ro[4*i+k]); }
/* stack.refine for m peaks. in (m,5): x, y, delta, va, vb. out (m,6): x, y, delta, va, vb, score; sN, sD (m,G) */
void refine_c(const i8*N,const i8*D,int SZ,const Geo*g,const Ref*f,const int*seg,int G,int sign,int m,const double*in,double*out,float*sN,float*sD,float un,float ud){
  int T=g->T; double X[4096],Y[4096]; float px[4096],py[4096];
  for(int i=0;i<m;i++){ const double*p=in+5*i; double c[5],q[4],best=0; float bN[64],bD[64],a[64],b[64]; reflex(f,log(p[2]),q);
    c[0]=p[0]+sign*(f->J[0]*q[0]+f->J[1]*q[1]); c[1]=p[1]+sign*(f->J[2]*q[0]+f->J[3]*q[1]); c[2]=p[3]/p[2]*f->pxrad+q[2]; c[3]=p[4]/p[2]*f->pxrad+q[3]; c[4]=log(p[2]);
    double st[5]={.5,.5,f->dv*.5,f->dv*.5,.08};
    #define EV(C,A_,B_,z_) { double Q_[4]; reflex(f,C[4],Q_); double dl=exp(C[4]),va=(C[2]-Q_[2])*dl/f->pxrad,vb=(C[3]-Q_[3])*dl/f->pxrad,ox=C[0]-sign*(Q_[0]*f->J[0]+Q_[1]*f->J[1]),oy=C[1]-sign*(Q_[0]*f->J[2]+Q_[1]*f->J[3]); \
      double r2=0; for(int k=0;k<3;k++){ double w=g->R0[k]+dl*g->n[k]; r2+=w*w; } double sp=sqrt(C[2]*C[2]+C[3]*C[3]); \
      path1(g,dl,va,vb,X,Y); for(int k=0;k<T;k++){ px[k]=sign*X[k]+ox; py[k]=sign*Y[k]+oy; } direct(N,D,SZ,T,1,px,py,seg,G,un,ud,A_,B_); float s_=0,w_=0; for(int k=0;k<G;k++){s_+=A_[k];w_+=B_[k];} \
      z_=(va*va+vb*vb>1.95*g->GM/sqrt(r2)||sp<f->rlo-.15||sp>f->rhi+.15)?-9.:s_/sqrtf(w_>1e-3f?w_:1e-3f); }
    EV(c,bN,bD,best);
    for(int it=0;it<24;it++){ double zb=-1e30,cb[5]; float tN[64],tD[64];
      for(int d=0;d<5;d++) for(int s=-1;s<=1;s+=2){ double C[5]; memcpy(C,c,40); C[d]+=s*st[d]; if(C[4]<f->dlo)C[4]=f->dlo; if(C[4]>f->dhi)C[4]=f->dhi; double z; EV(C,a,b,z); if(z>zb){ zb=z; memcpy(cb,C,40); memcpy(tN,a,4*G); memcpy(tD,b,4*G); } }
      if(zb>best+1e-4){ memcpy(c,cb,40); best=zb; memcpy(bN,tN,4*G); memcpy(bD,tD,4*G); } else for(int d=0;d<5;d++) st[d]/=2;
      if(st[0]<.06) break; }
    double Q[4]; reflex(f,c[4],Q); double dl=exp(c[4]),*o=out+6*i; o[0]=c[0]-sign*(Q[0]*f->J[0]+Q[1]*f->J[1]); o[1]=c[1]-sign*(Q[0]*f->J[2]+Q[1]*f->J[3]); o[2]=dl; o[3]=(c[2]-Q[2])*dl/f->pxrad; o[4]=(c[3]-Q[3])*dl/f->pxrad; o[5]=best; memcpy(sN+(long)i*G,bN,4*G); memcpy(sD+(long)i*G,bD,4*G); } }
/* mean velocity (sum of x_k path_k) of m tracks at one distance */
void rates_c(const Geo*g,double dl,int m,const double*va,const double*vb,const double*x,double*v){ double X[4096],Y[4096]; for(int j=0;j<m;j++){ path1(g,dl,va[j],vb[j],X,Y); double a=0,b=0; for(int k=0;k<g->T;k++){a+=x[k]*X[k];b+=x[k]*Y[k];} v[2*j]=a; v[2*j+1]=b; } }
