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

/* search2 with a first look in int8. Level 1 is the same (text copied from stack.c). Its sums are also kept as int8, rounded to steps of 2^r; 64 pixels at a
 time are added in level 2, and only where that sum could reach the floor (rounding allowed for) are the int16 sums of search2 made. That sum
 is made in two halves of the segments. Where the largest values of the pieces show that a half could pass 127 steps, the int16 sums are made in any case,
 so the map is the same as that of search2, always. */
int search3(const i8*N,const i8*D,int SZ,int nseg,const int*tb,int nl1,const int*l1seg,const i16*ds,const long*dsoff,
  int x0,int y0,int B,int nt,const int*e2,const i16*ex,float un,float ud,float dmin,const float*wt,float floor_,float*best,int*idx,float*bestd,double*tm2){
  double t0=omp_get_wtime(); int*bx=malloc(16L*nl1); long*pos=malloc(sizeof(long)*nl1); long tot=0;
  for(int e=0;e<nl1;e++){ bx[4*e]=bx[4*e+1]=1<<20; bx[4*e+2]=bx[4*e+3]=-(1<<20); }
  for(long j=0;j<nt;j++) for(int s=0;s<nseg;s++){ int*b=bx+4*e2[j*nseg+s]; const i16*q=ex+2*(j*nseg+s);
    if(q[0]<b[0])b[0]=q[0]; if(q[1]<b[1])b[1]=q[1]; if(q[0]>b[2])b[2]=q[0]; if(q[1]>b[3])b[3]=q[1]; }
  for(int e=0;e<nl1;e++){ int*b=bx+4*e; b[2]=(b[2]-b[0]+B+31)/32*32; b[3]=b[3]-b[1]+B; pos[e]=tot; tot+=(long)b[2]*b[3]; }
  static i16*buf=0; static long cap=0; if(2*tot+256>cap){ free(buf); cap=(long)((2*tot+256)*1.15); long by=(cap*2/2097152+1)*2097152; buf=aligned_alloc(2097152,by); if(!buf){cap=0;return -1;} madvise(buf,by,MADV_HUGEPAGE); }
  i16*SN=buf,*SD=buf+((tot+63)/64)*64;
  // level 1, segment by segment: copy the region it needs into a compact zero-padded block, then sum in bands of rows
  #pragma omp parallel
  { i8*C=0; long cc=0;
  #pragma omp for schedule(dynamic,1)
  for(int s=0;s<nseg;s++){ int n0=tb[s],nk=tb[s+1]-n0,xa=1<<20,ya=1<<20,xb=-(1<<20),yb=-(1<<20),oa=1<<20,ob=-(1<<20);
    for(int e=0;e<nl1;e++) if(l1seg[e]==s){ const int*c=bx+4*e; if(c[1]<oa)oa=c[1]; if(c[1]+c[3]>ob)ob=c[1]+c[3];
      for(int k=0;k<nk;k++){ const i16*q=ds+2*(dsoff[e]+k); if(c[0]+q[0]<xa)xa=c[0]+q[0]; if(c[1]+q[1]<ya)ya=c[1]+q[1]; if(c[0]+c[2]+q[0]>xb)xb=c[0]+c[2]+q[0]; if(c[1]+c[3]+q[1]>yb)yb=c[1]+c[3]+q[1]; } }
    if(xb<xa) continue;
    long W=((xb-xa+63)/64)*64+64,H=yb-ya,P=W*H,by=((2*P*nk)/2097152+1)*2097152; if(by>cc){ free(C); C=aligned_alloc(2097152,by); cc=by; madvise(C,by,MADV_HUGEPAGE); }
    int u0=x0+xa<0?-(x0+xa):0,u1=x0+xb>SZ?SZ-x0-xa:xb-xa;
    for(int k=0;k<nk;k++) for(long y=0;y<H;y++){ i8*a=C+(2*k*H+y)*W,*b=C+((2*k+1)*H+y)*W; long Y=y0+ya+y; memset(a,0x80,W); memset(b,0x80,W);
      if(Y>=0&&Y<SZ&&u1>u0){ long o=((long)(n0+k)*SZ+Y)*SZ+x0+xa; const i8*p=N+o,*q=D+o; for(int x=u0;x<u1;x++){ a[x]=p[x]^0x80; b[x]=q[x]^0x80; } } }
    for(int o0=oa;o0<ob;o0+=16) for(int e=0;e<nl1;e++) if(l1seg[e]==s){ const int*c=bx+4*e; int w=c[2]; int ra=o0-c[1],rb=ra+16; if(ra<0)ra=0; if(rb>c[3])rb=c[3];
      for(int r=ra;r<rb;r++) for(int m=0;m<2;m++){ i16*O=(m?SD:SN)+pos[e]+(long)r*w; const i8*p[256]; for(int k=0;k<nk;k++){ const i16*q=ds+2*(dsoff[e]+k); p[k]=C+((2*k+m)*H+(c[1]+q[1]+r-ya))*W+c[0]+q[0]-xa; }
        /* bytes are stored plus 128. Words hold 256 odd + even: the sum of words minus 256 times the sum of the odd bytes is the sum of the even ones (mod 65536) */
        const __m512i lo=_mm512_set_epi16(47,15,46,14,45,13,44,12,43,11,42,10,41,9,40,8,39,7,38,6,37,5,36,4,35,3,34,2,33,1,32,0),hi=_mm512_add_epi16(lo,_mm512_set1_epi16(16)),bias=_mm512_set1_epi16(128*nk); int x=0;
        for(;x+64<=w;x+=64){ __m512i v=_mm512_setzero_si512(),d=v; for(int k=0;k<nk;k++){ __m512i a=_mm512_loadu_si512(p[k]+x); v=_mm512_add_epi16(v,a); d=_mm512_add_epi16(d,_mm512_srli_epi16(a,8)); }
          __m512i c=_mm512_sub_epi16(_mm512_sub_epi16(v,_mm512_slli_epi16(d,8)),bias); d=_mm512_sub_epi16(d,bias); _mm512_storeu_si512(O+x,_mm512_permutex2var_epi16(c,lo,d)); _mm512_storeu_si512(O+x+32,_mm512_permutex2var_epi16(c,hi,d)); }
        for(;x<w;x+=32){ __m512i v=_mm512_setzero_si512(); for(int k=0;k<nk;k++) v=_mm512_add_epi16(v,_mm512_cvtepu8_epi16(_mm256_loadu_si256((const void*)(p[k]+x)))); _mm512_storeu_si512(O+x,_mm512_sub_epi16(v,bias)); } } }
  } free(C); }
  double t1=omp_get_wtime(); const int RB=8; float fu=sqrtf(ud)/un; float w1=0; for(int j=0;j<nt;j++) if(wt[j]>w1) w1=wt[j];
  float t0_=floor_/w1*sqrtf(dmin)*un; int r8=0; while(r8<8&&t0_/(2<<r8)>=26) r8++;          /* lowest threshold of any track: 26 to 52 steps */
  static i8*b8=0; static long c8=0; if(tot+256>c8){ free(b8); c8=(long)((tot+256)*1.15); long by=(c8/2097152+1)*2097152; b8=aligned_alloc(2097152,by); if(!b8){c8=0;return -1;} madvise(b8,by,MADV_HUGEPAGE); }
  { __m512i h=_mm512_set1_epi16(r8?1<<(r8-1):0); for(long i=0;i<tot;i+=32) _mm256_storeu_si256((void*)(b8+i),_mm512_cvtsepi16_epi8(_mm512_srai_epi16(_mm512_adds_epi16(_mm512_loadu_si512(SN+i),h),r8))); }
  /* least variance sum in windows of 16 rows x 64 columns that start every 8 rows and 32 columns: any 8 x 32 px piece of a sum lies in one of them */
  long*mp=malloc(sizeof(long)*nl1); long mt=0; for(int e=0;e<nl1;e++){ mp[e]=mt; mt+=(long)(bx[4*e+2]/32+9)*(bx[4*e+3]/8+2); } i16*MN=aligned_alloc(64,(mt*2/64+2)*64),*MX=aligned_alloc(64,(mt*2/64+2)*64);
  for(int e=0;e<nl1;e++){ int w=bx[4*e+2],h=bx[4*e+3],nx=w/32,ny=(h+7)/8,sx=nx+9; i16*m=MN+mp[e],*mx=MX+mp[e]; i16 tmp[64]; const i16*d=SD+pos[e],*nn_=SN+pos[e]; long nn=(long)sx*(h/8+2); for(long k=0;k<nn;k++){ m[k]=32767; mx[k]=0; }
    for(int y=0;y<ny;y++) for(int x=0;x<nx;x++){ __m512i v=_mm512_set1_epi16(32767),u=_mm512_setzero_si512(); for(int r=8*y;r<8*y+8&&r<h;r++){ v=_mm512_min_epi16(v,_mm512_loadu_si512(d+(long)r*w+32*x)); u=_mm512_max_epi16(u,_mm512_loadu_si512(nn_+(long)r*w+32*x)); } _mm512_storeu_si512(tmp,v); _mm512_storeu_si512(tmp+32,u); i16 a=32767,c=0; for(int k=0;k<32;k++){ if(tmp[k]<a) a=tmp[k]; if(tmp[32+k]>c) c=tmp[32+k]; } c=(c>>r8)+1;
      for(int p=y?y-1:0;p<=y;p++) for(int q=x?x-1:0;q<=x;q++) { if(a<m[p*sx+q]) m[p*sx+q]=a; if(c>mx[p*sx+q]) mx[p*sx+q]=c; } } }
  for(int yb=0;yb<B;yb+=RB){ int nr=yb+RB>B?B-yb:RB; long po[64]; int wd[64];
    for(int j=0;j<nt;j++){ __m128i lb=_mm_setzero_si128(),h0=lb,h1=lb; const int S2=nseg/2;
      for(int s=0;s<nseg;s++){ int e=e2[(long)j*nseg+s]; const i16*q=ex+2*((long)j*nseg+s); const int*c=bx+4*e; int oy=yb+q[1]-c[1],ox=q[0]-c[0]; po[s]=pos[e]+(long)oy*c[2]+ox; wd[s]=c[2]; long wi=mp[e]+(oy>>3)*(c[2]/32+9)+(ox>>5); __m128i z=_mm_loadu_si128((const void*)(MN+wi)),z2=_mm_loadu_si128((const void*)(MX+wi)); if(s<S2) h0=_mm_adds_epi16(h0,z2); else h1=_mm_adds_epi16(h1,z2); lb=s?_mm_adds_epi16(lb,z):z; }
      __m256 lw=_mm256_max_ps(_mm256_set1_ps(dmin*ud),_mm256_cvtepi32_ps(_mm256_cvtepi16_epi32(lb))); __m256i ti=_mm256_sub_epi32(_mm256_cvttps_epi32(_mm256_mul_ps(_mm256_set1_ps(floor_/wt[j]*un/sqrtf(ud)*.9999f),_mm256_sqrt_ps(lw))),_mm256_set1_epi32(1));
      ti=_mm256_min_epi32(ti,_mm256_set1_epi32(32766)); int t16[8]; _mm256_storeu_si256((void*)t16,ti); __m512i T8[4]; { int q8=nseg*(r8?1<<(r8-1):0); int a8[8]; for(int k=0;k<8;k++){ int v=((t16[k]-q8)>>r8)-1; a8[k]=v>120?120:v; } for(int k=0;k<4;k++) T8[k]=_mm512_inserti64x4(_mm512_castsi256_si512(_mm256_set1_epi8((i8)a8[2*k])),_mm256_set1_epi8((i8)a8[2*k+1]),1); }
      __m512 F=_mm512_set1_ps(fu*wt[j]),mn=_mm512_set1_ps(dmin*ud),fl=_mm512_set1_ps(floor_); __m512i J=_mm512_set1_epi32(j);
      int force=_mm_movemask_epi8(_mm_packs_epi16(_mm_cmpgt_epi16(_mm_max_epi16(h0,h1),_mm_set1_epi16(127)),_mm_setzero_si128()));
      for(int r=0;r<nr;r++){ __m512i a0,a1,a2,a3,c0,c1,c2,c3; int s=0; { const i8*p=b8+po[0]+(long)r*wd[0]; a0=_mm512_loadu_si512(p); a1=_mm512_loadu_si512(p+64); a2=_mm512_loadu_si512(p+128); a3=_mm512_loadu_si512(p+192); }
        #define ADD4(a0,a1,a2,a3) { const i8*p=b8+po[s]+(long)r*wd[s]; a0=_mm512_adds_epi8(a0,_mm512_loadu_si512(p)); a1=_mm512_adds_epi8(a1,_mm512_loadu_si512(p+64)); a2=_mm512_adds_epi8(a2,_mm512_loadu_si512(p+128)); a3=_mm512_adds_epi8(a3,_mm512_loadu_si512(p+192)); }
        for(s=1;s<S2;s++) ADD4(a0,a1,a2,a3); { const i8*p=b8+po[s]+(long)r*wd[s]; c0=_mm512_loadu_si512(p); c1=_mm512_loadu_si512(p+64); c2=_mm512_loadu_si512(p+128); c3=_mm512_loadu_si512(p+192); } for(s=S2+1;s<nseg;s++) ADD4(c0,c1,c2,c3);
        __mmask64 k0=_mm512_cmpgt_epi8_mask(_mm512_adds_epi8(a0,c0),T8[0]),k1=_mm512_cmpgt_epi8_mask(_mm512_adds_epi8(a1,c1),T8[1]),k2=_mm512_cmpgt_epi8_mask(_mm512_adds_epi8(a2,c2),T8[2]),k3=_mm512_cmpgt_epi8_mask(_mm512_adds_epi8(a3,c3),T8[3]); if(!(k0|k1|k2|k3|force)) continue;
        uint32_t m8[8]={k0,k0>>32,k1,k1>>32,k2,k2>>32,k3,k3>>32};
        for(int x=0;x<B;x+=32){ if(!m8[x>>5]&&!(force>>(x>>5)&1)) continue;
        __m512i v=_mm512_loadu_si512(SN+po[0]+(long)r*wd[0]+x); for(int s=1;s<nseg;s++) v=_mm512_adds_epi16(v,_mm512_loadu_si512(SN+po[s]+(long)r*wd[s]+x));
        __mmask32 any=_mm512_cmpgt_epi16_mask(v,_mm512_set1_epi16((i16)t16[x>>5])); if(!any) continue;
        __m512i u=_mm512_loadu_si512(SD+po[0]+(long)r*wd[0]+x); for(int s=1;s<nseg;s++) u=_mm512_adds_epi16(u,_mm512_loadu_si512(SD+po[s]+(long)r*wd[s]+x));
        for(int h=0;h<2;h++){ if(!((any>>(16*h))&0xFFFF)) continue; long g=(long)(yb+r)*B+x+16*h;
          __m512 a=_mm512_cvtepi32_ps(_mm512_cvtepi16_epi32(h?_mm512_extracti64x4_epi64(v,1):_mm512_castsi512_si256(v))),b=_mm512_cvtepi32_ps(_mm512_cvtepi16_epi32(h?_mm512_extracti64x4_epi64(u,1):_mm512_castsi512_si256(u)));
          __m512 z=_mm512_mul_ps(_mm512_mul_ps(a,F),_mm512_rsqrt14_ps(_mm512_max_ps(b,mn))); __m512 o=_mm512_max_ps(_mm512_loadu_ps(best+g),fl);
          __mmask16 m=_mm512_mask_cmp_ps_mask(_mm512_cmp_ps_mask(b,mn,_CMP_GE_OQ),z,o,_CMP_GT_OQ);
          if(m){_mm512_mask_storeu_ps(best+g,m,z); _mm512_mask_storeu_epi32(idx+g,m,J); _mm512_mask_storeu_ps(bestd+g,m,b);} } } } } }
  if(tm2){tm2[0]=t1-t0;tm2[1]=omp_get_wtime()-t1;} free(pos); free(bx); free(mp); free(MN); free(MX); return 0; }
