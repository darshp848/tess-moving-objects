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
