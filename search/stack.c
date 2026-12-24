// Two-level shift-and-stack on int8 cubes. gcc -O3 -march=native -ffast-math -fopenmp
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
#include <sys/mman.h>
#include <immintrin.h>
typedef int16_t i16; typedef int8_t i8;

static inline void addrow(i16*o,const i8*a,int n){
  int k=0; for(;k+32<=n;k+=32) _mm512_storeu_si512(o+k,_mm512_add_epi16(_mm512_loadu_si512(o+k),_mm512_cvtepi8_epi16(_mm256_loadu_si256((const void*)(a+k)))));
  for(;k<n;k++) o[k]+=a[k];
}
// correlate one float image stack with a kernel, x-restricted: valid zero padding
void corr(const float*A,int T,int H,int W,const float*K,int h,float*O){
  int m=2*h+1;
  for(int t=0;t<T;t++){ const float*a=A+(size_t)t*H*W; float*o=O+(size_t)t*H*W; memset(o,0,sizeof(float)*H*W);
    for(int y=0;y<H;y++) for(int j=-h;j<=h;j++){ int q=y+j; if(q<0||q>=H) continue;
      for(int i=-h;i<=h;i++){ float k=K[(j+h)*m+i+h]; int xa=i<0?-i:0, xb=i>0?W-i:W; const float*r=a+q*W+i; float*p=o+y*W; for(int x=xa;x<xb;x++) p[x]+=k*r[x]; } }
  }
}
/* Search one output block.
 N,D: cubes (T,S,S) int8. Output pixels [x0,x0+B)x[y0,y0+B) at tref.
 Segments s: time bins tb[s]..tb[s+1]. Level 1: for segment s, nv[s] velocities, integer shifts sh1[(s0+v)*? ] :
 l1off[s]: start index in l1 list; for each l1 entry e, shifts per bin given in ds[ dsoff[e] + (k-tb[s]) ][2] (dx,dy).
 Region of each segment: rx0[s],ry0[s] offset (relative to block), rw[s],rh[s].
 Level 2: per track j: for each s: l1 entry id e2[j*S+s] (global), and extra shift ex[j*S+s][2] (px at segment ref).
 score = sumN / sqrt(sumD); needs sumD >= dmin.  best/idx per pixel, for the block. */
int search(const i8*N,const i8*D,int SZ,int nseg,const int*tb,int nl1,const int*l1seg,const i16*ds,const long*dsoff,
  const int*rx,const int*ry,const int*rw,const int*rh,int x0,int y0,int B,int nt,const int*e2,const i16*ex,
  float un,float ud,float dmin,const float*wt,float*best,int*idx,float*bestd){
  long*pos=malloc(sizeof(long)*nl1); long tot=0;
  for(int e=0;e<nl1;e++){int s=l1seg[e]; pos[e]=tot; tot+=(long)rw[s]*rh[s];}
  // one buffer per process, kept between calls: fresh gigabyte allocations cost more in page faults than the sums
  static i16*buf=0; static long cap=0; if(2*tot+256>cap){ free(buf); cap=(long)((2*tot+256)*1.15); long by=(cap*2/2097152+1)*2097152; buf=aligned_alloc(2097152,by); if(!buf){cap=0;return -1;} madvise(buf,by,MADV_HUGEPAGE); }
  i16*SN=buf,*SD=buf+((tot+63)/64)*64;
  #pragma omp parallel for schedule(dynamic,2)
  for(int e=0;e<nl1;e++){ int s=l1seg[e],w=rw[s],h=rh[s]; i16*n=SN+pos[e],*d=SD+pos[e]; memset(n,0,2L*w*h); memset(d,0,2L*w*h);
    for(int r=0;r<h;r++){ i16*nr=n+(long)r*w,*dr=d+(long)r*w;
     for(int k=tb[s];k<tb[s+1];k++){ const i16*q=ds+2*(dsoff[e]+k-tb[s]);
      int y=y0+ry[s]+r+q[1]; if(y<0||y>=SZ) continue;
      int xs=x0+rx[s]+q[0]; int a=xs<0?-xs:0; int b=xs+w>SZ?SZ-xs:w; if(b<=a) continue;
      long o=(long)k*SZ*SZ+(long)y*SZ+xs; addrow(nr+a,N+o+a,b-a); addrow(dr+a,D+o+a,b-a); } } }
  const int RB=8; float fu=sqrtf(ud)/un;
  #pragma omp parallel for schedule(dynamic,1)
  for(int yb=0;yb<B;yb+=RB){ int nr=yb+RB>B?B-yb:RB; int M=nr*B;
    i16 *n=aligned_alloc(64,M*2+64),*d=aligned_alloc(64,M*2+64); float*bb=best+(long)yb*B; int*ii=idx+(long)yb*B; float*bd=bestd+(long)yb*B;
    for(int j=0;j<nt;j++){ memset(n,0,M*2); memset(d,0,M*2);
      for(int s=0;s<nseg;s++){ int e=e2[(long)j*nseg+s]; const i16*q=ex+2*((long)j*nseg+s); int w=rw[s];
        for(int r=0;r<nr;r++){ long o=pos[e]+(long)(yb+r+q[1]-ry[s])*w+(q[0]-rx[s]); const i16*a=SN+o,*b=SD+o; i16*nn=n+r*B,*dd=d+r*B;
          for(int x=0;x<B;x+=32){ _mm512_store_si512(nn+x,_mm512_adds_epi16(_mm512_load_si512(nn+x),_mm512_loadu_si512(a+x)));
                                  _mm512_store_si512(dd+x,_mm512_adds_epi16(_mm512_load_si512(dd+x),_mm512_loadu_si512(b+x))); } } }
      __m512 F=_mm512_set1_ps(fu*wt[j]),mn=_mm512_set1_ps(dmin*ud); __m512i J=_mm512_set1_epi32(j);
      for(int x=0;x<M;x+=16){ __m512 a=_mm512_cvtepi32_ps(_mm512_cvtepi16_epi32(_mm256_load_si256((void*)(n+x)))),b=_mm512_cvtepi32_ps(_mm512_cvtepi16_epi32(_mm256_load_si256((void*)(d+x))));
        __m512 z=_mm512_mul_ps(_mm512_mul_ps(a,F),_mm512_rsqrt14_ps(_mm512_max_ps(b,mn)));
        __m512 o=_mm512_loadu_ps(bb+x); __mmask16 m=_mm512_mask_cmp_ps_mask(_mm512_cmp_ps_mask(b,mn,_CMP_GE_OQ),z,o,_CMP_GT_OQ);
        if(m){_mm512_storeu_ps(bb+x,_mm512_mask_mov_ps(o,m,z)); _mm512_mask_storeu_epi32(ii+x,m,J); _mm512_mask_storeu_ps(bd+x,m,b);} } }
    free(n);free(d); }
  free(pos); return 0; }

/* Same search, faster. Below `floor_` (S/N units, after wt) the map is left at 0, so the variance sum and the score are
 computed only where the numerator could reach it: n >= floor_/wt * un * sqrt(dmin). Level-1 boxes are per velocity cell.
 Sums are held in registers. tm2: seconds spent in level 1 and level 2 (may be NULL). */
int search2(const i8*N,const i8*D,int SZ,int nseg,const int*tb,int nl1,const int*l1seg,const i16*ds,const long*dsoff,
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
    for(int k=0;k<nk;k++) for(long y=0;y<H;y++){ i8*a=C+(2*k*H+y)*W,*b=C+((2*k+1)*H+y)*W; long Y=y0+ya+y; memset(a,0,W); memset(b,0,W);
      if(Y>=0&&Y<SZ&&u1>u0){ long o=((long)(n0+k)*SZ+Y)*SZ+x0+xa; memcpy(a+u0,N+o+u0,u1-u0); memcpy(b+u0,D+o+u0,u1-u0); } }
    for(int o0=oa;o0<ob;o0+=16) for(int e=0;e<nl1;e++) if(l1seg[e]==s){ const int*c=bx+4*e; int w=c[2]; int ra=o0-c[1],rb=ra+16; if(ra<0)ra=0; if(rb>c[3])rb=c[3];
      for(int r=ra;r<rb;r++) for(int m=0;m<2;m++){ i16*O=(m?SD:SN)+pos[e]+(long)r*w; const i8*p[256]; for(int k=0;k<nk;k++){ const i16*q=ds+2*(dsoff[e]+k); p[k]=C+((2*k+m)*H+(c[1]+q[1]+r-ya))*W+c[0]+q[0]-xa; }
        for(int x=0;x<w;x+=32){ __m512i v=_mm512_setzero_si512(); for(int k=0;k<nk;k++) v=_mm512_add_epi16(v,_mm512_cvtepi8_epi16(_mm256_loadu_si256((const void*)(p[k]+x)))); _mm512_storeu_si512(O+x,v); } } }
  } free(C); }
  double t1=omp_get_wtime(); const int RB=8; float fu=sqrtf(ud)/un;
  #pragma omp parallel for schedule(dynamic,1)
  for(int yb=0;yb<B;yb+=RB){ int nr=yb+RB>B?B-yb:RB; const i16*pa[64],*pb[64];
    for(int j=0;j<nt;j++){
      for(int s=0;s<nseg;s++){ int e=e2[(long)j*nseg+s]; const i16*q=ex+2*((long)j*nseg+s); const int*c=bx+4*e; long o=pos[e]+(long)(yb+q[1]-c[1])*c[2]+(q[0]-c[0]); pa[s]=SN+o; pb[s]=SD+o; }
      float th=floor_/wt[j]*sqrtf(dmin)*un; int ti=(int)floorf(th)-1; if(ti>32766)ti=32766; __m512i TH=_mm512_set1_epi16((i16)ti);
      __m512 F=_mm512_set1_ps(fu*wt[j]),mn=_mm512_set1_ps(dmin*ud),fl=_mm512_set1_ps(floor_); __m512i J=_mm512_set1_epi32(j);
      for(int r=0;r<nr;r++) for(int x=0;x<B;x+=32){
        __m512i v=_mm512_loadu_si512(pa[0]+(long)r*bx[4*e2[(long)j*nseg]+2]+x);
        for(int s=1;s<nseg;s++) v=_mm512_adds_epi16(v,_mm512_loadu_si512(pa[s]+(long)r*bx[4*e2[(long)j*nseg+s]+2]+x));
        __mmask32 any=_mm512_cmpgt_epi16_mask(v,TH); if(!any) continue;
        __m512i u=_mm512_loadu_si512(pb[0]+(long)r*bx[4*e2[(long)j*nseg]+2]+x);
        for(int s=1;s<nseg;s++) u=_mm512_adds_epi16(u,_mm512_loadu_si512(pb[s]+(long)r*bx[4*e2[(long)j*nseg+s]+2]+x));
        for(int h=0;h<2;h++){ if(!((any>>(16*h))&0xFFFF)) continue; long g=(long)(yb+r)*B+x+16*h;
          __m512 a=_mm512_cvtepi32_ps(_mm512_cvtepi16_epi32(h?_mm512_extracti64x4_epi64(v,1):_mm512_castsi512_si256(v))),b=_mm512_cvtepi32_ps(_mm512_cvtepi16_epi32(h?_mm512_extracti64x4_epi64(u,1):_mm512_castsi512_si256(u)));
          __m512 z=_mm512_mul_ps(_mm512_mul_ps(a,F),_mm512_rsqrt14_ps(_mm512_max_ps(b,mn))); __m512 o=_mm512_max_ps(_mm512_loadu_ps(best+g),fl);
          __mmask16 m=_mm512_mask_cmp_ps_mask(_mm512_cmp_ps_mask(b,mn,_CMP_GE_OQ),z,o,_CMP_GT_OQ);
          if(m){_mm512_mask_storeu_ps(best+g,m,z); _mm512_mask_storeu_epi32(idx+g,m,J); _mm512_mask_storeu_ps(bestd+g,m,b);} } } } }
  if(tm2){tm2[0]=t1-t0;tm2[1]=omp_get_wtime()-t1;} free(pos); free(bx); return 0; }

/* Direct sums with bilinear interpolation for m tracks: px,py (m,T) positions; outputs per segment sums gN,gD (m,G). */
void direct(const i8*N,const i8*D,int SZ,int T,int m,const float*px,const float*py,const int*g,int G,float un,float ud,float*gN,float*gD){
  #pragma omp parallel for schedule(dynamic,16)
  for(int j=0;j<m;j++){ float*a=gN+(long)j*G,*b=gD+(long)j*G; memset(a,0,4*G);memset(b,0,4*G);
    for(int k=0;k<T;k++){ float x=px[(long)j*T+k],y=py[(long)j*T+k]; int ix=floorf(x),iy=floorf(y); if(ix<0||iy<0||ix>=SZ-1||iy>=SZ-1) continue; float u=x-ix,v=y-iy;
      long o=(long)k*SZ*SZ+(long)iy*SZ+ix; const i8*p=N+o,*q=D+o;
      a[g[k]]+=((1-v)*((1-u)*p[0]+u*p[1])+v*((1-u)*p[SZ]+u*p[SZ+1]))/un; b[g[k]]+=((1-v)*((1-u)*q[0]+u*q[1])+v*((1-u)*q[SZ]+u*q[SZ+1]))/ud; } } }
// clipped rms along axis 0 for X (T,P), rows contiguous. 3 passes at 3 sigma starting from a robust seed s0.
void crms0(const float*X,int T,int P,float*s){ float*a=malloc(4*P),*c=malloc(4*P);
  for(int it=0;it<3;it++){ for(int p=0;p<P;p++){a[p]=0;c[p]=0;}
    for(int t=0;t<T;t++){const float*x=X+(size_t)t*P; for(int p=0;p<P;p++){ float q=x[p]*x[p]; float m=q<9*s[p]*s[p]; a[p]+=m*q; c[p]+=m; }}
    for(int p=0;p<P;p++) s[p]=sqrtf(a[p]/fmaxf(c[p],1)*1.0275f); } free(a);free(c);}
void crms1(const float*X,int T,int P,float*s){ for(int t=0;t<T;t++){const float*x=X+(size_t)t*P;
  for(int it=0;it<3;it++){ float a=0,c=0,l=9*s[t]*s[t]; for(int p=0;p<P;p++){float q=x[p]*x[p]; float m=q<l; a+=m*q;c+=m;} s[t]=sqrtf(a/fmaxf(c,1)*1.0275f);} } }
void clip2(float*X,int T,int P,const float*lim){ for(int t=0;t<T;t++){float*x=X+(size_t)t*P; for(int p=0;p<P;p++) x[p]=fminf(fmaxf(x[p],-lim[p]),lim[p]);} }
