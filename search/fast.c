/* Faster kernels for load.py and clean.py (search/fast.py). Same arithmetic as the numpy lines they replace.
 gcc -O3 -march=native -ffp-contract=off -fno-math-errno -fno-trapping-math */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <immintrin.h>
typedef int8_t i8;
static inline float fmin2(float a,float b){return a<b?a:b;}
static inline float fmax2(float a,float b){return a>b?a:b;}

/* k-th smallest (0-based) of a[0..n); a is reordered, everything after k is >= a[k] */
static float kth(float*a,long n,long k){ long l=0,r=n-1; while(l<r){ float p=a[(l+r)>>1]; long i=l,j=r;
  while(i<=j){ while(a[i]<p)i++; while(a[j]>p)j--; if(i<=j){float t=a[i];a[i]=a[j];a[j]=t;i++;j--;} }
  if(k<=j)r=j; else if(k>=i)l=i; else break; } return a[k]; }
/* numpy median */
static float med(float*a,long n){ if(n<1) return NAN; long k=n/2; float hi=kth(a,n,k); if(n&1) return hi; float lo=a[0]; for(long i=1;i<k;i++) if(a[i]>lo) lo=a[i]; return (lo+hi)*.5f; }

/* ---- load ---- */
/* big-endian float image, rows of `stride` floats, wanted columns x0..x0+2048; D = nan_to_num(A) - ref (ref may be NULL). Returns finite count. */
long fr_read(const uint8_t*raw,int stride,int x0,const float*ref,float*D){ const int S=2048; long fin=0;
  const __m512i sw=_mm512_broadcast_i32x4(_mm_set_epi8(12,13,14,15,8,9,10,11,4,5,6,7,0,1,2,3)),ex=_mm512_set1_epi32(0x7f800000);
  for(int y=0;y<S;y++){ const uint8_t*p=raw+4L*((long)y*stride+x0); float*d=D+(long)y*S; const float*r=ref?ref+(long)y*S:0;
    for(int x=0;x<S;x+=16){ __m512i v=_mm512_shuffle_epi8(_mm512_loadu_si512(p+4*x),sw); __mmask16 ok=_mm512_cmpneq_epi32_mask(_mm512_and_si512(v,ex),ex); fin+=__builtin_popcount(ok);
      __m512 a=_mm512_castsi512_ps(v); if(ok!=0xFFFF){ __mmask16 nan=_mm512_cmp_ps_mask(a,a,_CMP_UNORD_Q); a=_mm512_maskz_mov_ps(~nan,_mm512_max_ps(_mm512_set1_ps(-3.4028234663852886e38f),_mm512_min_ps(_mm512_set1_ps(3.4028234663852886e38f),a))); } if(r) a=_mm512_sub_ps(a,_mm512_loadu_ps(r+x)); _mm512_storeu_ps(d+x,a); } }
  return fin; }
/* medians of the 64 x 64 cells of 32 px, every second pixel */
void fr_cells(const float*D,float*g){ float b[256]; for(int c=0;c<64;c++) for(int e=0;e<64;e++){ int n=0;
  for(int y=0;y<32;y+=2){ const float*d=D+(long)(c*32+y)*2048+e*32; for(int x=0;x<32;x+=2) b[n++]=d[x]; } g[c*64+e]=med(b,256); } }
/* D -= bilinear(g), acc += D, returns 1.4826 median |D[::8,::8]| */
float fr_add(float*D,const float*g,float*acc,int first){ const int S=2048,c=64; static __thread float*b=0; if(!b) b=malloc(4*65536); int ix[2048]; float fx[2048],r[64],q0[2048],q1[2048]; long n=0;
  for(int i=0;i<S;i++){ double x=(i+.5)/32-.5; if(x<0)x=0; if(x>c-1)x=c-1; int k=(int)x; if(k>c-2)k=c-2; ix[i]=k; fx[i]=(float)(x-k); }
  for(int y=0;y<S;y++){ const float*a=g+(long)ix[y]*c,*e=a+c; float f=fx[y],o=1-f; for(int k=0;k<c;k++) r[k]=a[k]*o+e[k]*f;
    for(int x=0;x<S;x++){ q0[x]=r[ix[x]]; q1[x]=r[ix[x]+1]; }
    float*d=D+(long)y*S,*h=acc+(long)y*S;
    if(first) for(int x=0;x<S;x++){ d[x]-=q0[x]*(1-fx[x])+q1[x]*fx[x]; h[x]=d[x]; }
    else for(int x=0;x<S;x++){ d[x]-=q0[x]*(1-fx[x])+q1[x]*fx[x]; h[x]+=d[x]; }
    if(y%8==0) for(int x=0;x<S;x+=8) b[n++]=fabsf(d[x]); }
  return 1.4826f*med(b,n); }
/* cube[b] = clip(acc/m) as half floats */
void fr_half(const float*acc,int m,uint16_t*o){ __m512 M=_mm512_set1_ps(m),hi=_mm512_set1_ps(6e4f),lo=_mm512_set1_ps(-6e4f);
  for(long i=0;i<2048L*2048;i+=16) _mm256_storeu_si256((void*)(o+i),_mm512_cvtps_ph(_mm512_max_ps(lo,_mm512_min_ps(hi,_mm512_div_ps(_mm512_loadu_ps(acc+i),M))),_MM_FROUND_TO_NEAREST_INT|_MM_FROUND_NO_EXC)); }

/* ---- clean ---- */
/* X (nb, h*w): mean over the cube bins of each group, columns x0..x0+w, rows ya..ya+h. The cube holds NR rows from row y00 */
void cl_read(const uint16_t*cube,int SZ,int NR,int y00,const int*idx,const int*goff,int nb,int ya,int h,int x0,int w,float*X){
  #define RD(o) _mm512_cvtph_ps(_mm256_loadu_si256((const void*)(o)))
  for(int b=0;b<nb;b++){ float*o=X+(long)b*h*w; int n=goff[b+1]-goff[b]; __m512 M=_mm512_set1_ps(n);
    for(int y=0;y<h;y++) for(int x=0;x<w;x+=16){ long q=(long)(ya-y00+y)*SZ+x0+x; __m512 a=RD(cube+(long)idx[goff[b]]*NR*SZ+q);
      for(int k=goff[b]+1;k<goff[b+1];k++) a=_mm512_add_ps(a,RD(cube+(long)idx[k]*NR*SZ+q));
      if(n>1){ a=_mm512_div_ps(a,M); } _mm512_storeu_ps(o+(long)y*w+x,a); } } }
/* medians of 16 columns at once: Batcher's odd-even merge sort, one vector per element (order of comparisons does not depend on the data) */
static void sort16(__m512*v,int n){ for(int p=1;p<n;p*=2) for(int k=p;k>=1;k/=2) for(int j=k%p;j+k<n;j+=2*k) for(int i=0;i<k&&i+j+k<n;i++) if((i+j)/(2*p)==(i+j+k)/(2*p)){ __m512 a=v[i+j],b=v[i+j+k]; v[i+j]=_mm512_min_ps(a,b); v[i+j+k]=_mm512_max_ps(a,b); } }
static __m512 med16(__m512*v,int n){ sort16(v,n); return n&1?v[n/2]:_mm512_mul_ps(_mm512_add_ps(v[n/2-1],v[n/2]),_mm512_set1_ps(.5f)); }
/* per-pixel median of |X[::st]| (ab=1) or X[::st] */
void med0(const float*X,int T,int P,int st,int ab,float*out){ int n=(T+st-1)/st; __m512*v=aligned_alloc(64,64L*n);
  for(int p=0;p<P;p+=16){ __mmask16 m=P-p<16?(1<<(P-p))-1:0xFFFF; for(int i=0;i<n;i++){ __m512 a=_mm512_maskz_loadu_ps(m,X+(size_t)i*st*P+p); v[i]=ab?_mm512_abs_ps(a):a; } _mm512_mask_storeu_ps(out+p,m,med16(v,n)); } free(v); }
/* O = X[:, p0:p0+m] * w (per row), minus med (or NULL) */
void take(const float*X,int T,int P,int p0,int m,const float*w,float*O){ for(int t=0;t<T;t++){ const float*x=X+(size_t)t*P+p0; float*o=O+(size_t)t*m,a=w[t]; for(int p=0;p<m;p++) o[p]=x[p]*a; } }
void submed(float*X,int T,int P,const float*md){ for(int t=0;t<T;t++){ float*x=X+(size_t)t*P; for(int p=0;p<P;p++) x[p]-=md[p]; } }
/* Z = clip(Z/sg, -c, c) */
void divclip(float*Z,int T,int P,const float*sg,float c){ for(int t=0;t<T;t++){ float*z=Z+(size_t)t*P; for(int p=0;p<P;p++) z[p]=fmin2(fmax2(z[p]/sg[p],-c),c); } }
/* Y2 = Y - Z + clip(Z, +-3.5 sg) */
void unclip(const float*Y,const float*Z,int T,int P,const float*sg,float*O){ for(int t=0;t<T;t++){ size_t o=(size_t)t*P; for(int p=0;p<P;p++){ float l=3.5f*sg[p],z=Z[o+p]; O[o+p]=Y[o+p]-z+fmin2(fmax2(z,-l),l); } } }
void put(float*X,int T,int P,int p0,int m,const float*Z){ for(int t=0;t<T;t++) memcpy(X+(size_t)t*P+p0,Z+(size_t)t*m,4L*m); }
/* Z/sg row by row through crms1 of stack.c (passed as a pointer, so that the order of its sums stays the same) */
void rowrms(const float*Z,int T,int P,const float*sg,float*s,void(*crms1)(const float*,int,int,float*)){ float*b=malloc(4L*P),*u=aligned_alloc(64,(4L*P+63)/64*64);
  for(int t=0;t<T;t++){ const float*z=Z+(size_t)t*P; int n=0; for(int p=0;p<P;p++) u[p]=z[p]/sg[p]; for(int p=0;p<P;p+=37) b[n++]=fabsf(u[p]); s[t]=1.4826f*med(b,n)+1e-9f; crms1(u,1,P,s+t); } free(b); free(u); }
/* residual Z (T,P; still times w) -> R = r/sd in place, rt = sqrt(rho) per pixel. sd = sg s sqrt(rho); r = clip(Z/w/(sg s)) / sqrt(rho). slow: medians */
void finish(float*Z,int T,int P,const float*w,const float*s,const float*sg,float clip,int red,int slow,float*rt){
  int G=T/red; const int C=256; __m512*vb=aligned_alloc(64,64L*T); float*r=malloc(4L*T*C),*q=malloc(4L*G*C),rr[256],qq[256],ir[256];
  for(int p0=0;p0<P;p0+=C){ int m=P-p0<C?P-p0:C;
    for(int t=0;t<T;t++){ const float*z=Z+(size_t)t*P+p0; float*o=r+(size_t)t*C,a=w[t],e=s[t]; for(int p=0;p<m;p++) o[p]=fmin2(fmax2(z[p]/a/(sg[p0+p]*e),-clip),clip); }
    for(int g=0;g<G;g++){ float*o=q+(size_t)g*C; for(int p=0;p<m;p++) o[p]=0; for(int k=0;k<red;k++){ const float*z=r+(size_t)(g*red+k)*C; for(int p=0;p<m;p++) o[p]+=z[p]; } for(int p=0;p<m;p++) o[p]/=red; }
    if(slow) for(int p=0;p<m;p+=16){ __mmask16 k=m-p<16?(1<<(m-p))-1:0xFFFF; float a[16],c[16]; for(int g=0;g<G;g++){ __m512 v=_mm512_maskz_loadu_ps(k,q+(size_t)g*C+p); vb[g]=_mm512_mul_ps(v,v); } _mm512_storeu_ps(a,med16(vb,G)); for(int t=0;t<T;t++){ __m512 v=_mm512_maskz_loadu_ps(k,r+(size_t)t*C+p); vb[t]=_mm512_mul_ps(v,v); } _mm512_storeu_ps(c,med16(vb,T)); for(int i=0;i<16&&p+i<m;i++) ir[p+i]=fmax2(1,red*a[i]/.455f/fmax2(c[i]/.455f,.05f)/1.6f); }
    else { for(int p=0;p<m;p++) rr[p]=qq[p]=0; for(int t=0;t<T;t++){ const float*z=r+(size_t)t*C; for(int p=0;p<m;p++) rr[p]+=z[p]*z[p]; } for(int g=0;g<G;g++){ const float*z=q+(size_t)g*C; for(int p=0;p<m;p++) qq[p]+=z[p]*z[p]; }
      for(int p=0;p<m;p++) ir[p]=fmax2(1,red*(qq[p]/G)/fmax2(rr[p]/T,.05f)/1.2f); }
    for(int p=0;p<m;p++) rt[p0+p]=ir[p]=sqrtf(ir[p]);
    for(int t=0;t<T;t++){ float*z=Z+(size_t)t*P+p0; const float*o=r+(size_t)t*C; float e=s[t]; for(int p=0;p<m;p++) z[p]=o[p]/ir[p]/(sg[p0+p]*e*ir[p]); } }
  free(r);free(q);free(vb); }
/* k-th and (k-1)-th value of the variances of the good bins through a histogram of the float bits */
static float bigmed(const float*v,int T,long B,const uint8_t*bad){ static __thread int*H=0; const int SH=11; long nb=1L<<(31-SH); if(!H) H=malloc(4*nb); memset(H,0,4*nb); long n=0;
  for(int t=0;t<T;t++) if(!bad[t]){ const uint32_t*u=(const uint32_t*)(v+(size_t)t*B); for(long i=0;i<B;i++) H[(u[i]&0x7fffffff)>>SH]++; n+=B; }
  if(!n) return 0; long k=n/2,c=0,j=0; while(c+H[j]<=k){c+=H[j];j++;} long m=H[j]; float*a=malloc(4*m); long q=0;
  for(int t=0;t<T;t++) if(!bad[t]){ const uint32_t*u=(const uint32_t*)(v+(size_t)t*B); for(long i=0;i<B;i++) if(((u[i]&0x7fffffff)>>SH)==j) a[q++]=v[(size_t)t*B+i]; }
  float hi=kth(a,m,k-c),lo; if(n&1){free(a);return hi;}
  if(k-c>0){ lo=a[0]; for(long i=1;i<k-c;i++) if(a[i]>lo) lo=a[i]; } else { lo=0; for(int t=0;t<T;t++) if(!bad[t]) for(long i=0;i<B;i++){ float x=v[(size_t)t*B+i]; if(x<hi&&x>lo) lo=x; } }
  free(a); return (lo+hi)*.5f; }
/* Matched filter of the middle of three blocks of residuals (T, H, 128), with 3 columns of the neighbours (NULL at the chip edge). Weights are 1/sd^2 with
 sd = sg s rt; masked pixels (list mk: t, y, x with x from -3 to 130, sorted by t) have none. Same order of sums as corr() in stack.c.
 Writes int8 N and D into the cubes and returns the norm. */
float filt(const float*const*R,const float*const*sg,const float*const*rt,const float*const*sc,int T,int H,int oy,int cy,const float*K,const int*mk,long nm,double un,float ud,i8*N,i8*D,int SZ,int y0,int x0){
  const int B=128,W=B+6; float K2[49]; for(int i=0;i<49;i++) K2[i]=K[i]*K[i]; long S=(long)cy*B; float*n=aligned_alloc(64,4*S*T),*v=aligned_alloc(64,4*S*T); int LW=W+32; float*A=calloc((H+6)*(long)LW,4),*I=calloc((H+6)*(long)LW,4);
  uint8_t*bad=calloc(T,1); double*bf=malloc(8L*T); float*bs=malloc(4L*T); long im=0;
  for(int t=0;t<T;t++){
    for(int y=0;y<H;y++){ float*a=A+(long)(y+3)*LW; if(R[0]) memcpy(a,R[0]+((size_t)t*H+y)*B+B-3,12); memcpy(a+3,R[1]+((size_t)t*H+y)*B,4*B); if(R[2]) memcpy(a+3+B,R[2]+((size_t)t*H+y)*B,12); 
      float*b=I+(long)(y+3)*LW; for(int c=0;c<3;c++) if(sg[c]){ int x0_=c==0?B-3:0,x1=c==2?3:B,o=c==0?-(B-3):c==1?3:3+B; const float*g=sg[c]+(long)y*B,*r=rt[c]+(long)y*B; float e=sc[c][t]; for(int x=x0_;x<x1;x++){ float d=g[x]*e*r[x]; b[x+o]=1/(d*d); } } }
    for(;im<nm&&mk[3*im]==t;im++) I[(long)(mk[3*im+1]+3)*LW+mk[3*im+2]+3]=0;
    float*no=n+t*S,*vo=v+t*S;
    for(int m=0;m<2;m++){ const float*src=m?I:A,*k7=m?K2:K; float*out=m?vo:no;
      for(int y=0;y<cy;y++) for(int x=0;x<B;x+=64){ __m512 a=_mm512_setzero_ps(),b=a,c=a,d=a; for(int j=0;j<7;j++){ const float*r=src+(long)(oy+y+j)*LW+x; for(int i=0;i<7;i++){ __m512 k=_mm512_set1_ps(k7[j*7+i]); a=_mm512_fmadd_ps(k,_mm512_loadu_ps(r+i),a); b=_mm512_fmadd_ps(k,_mm512_loadu_ps(r+i+16),b); c=_mm512_fmadd_ps(k,_mm512_loadu_ps(r+i+32),c); d=_mm512_fmadd_ps(k,_mm512_loadu_ps(r+i+48),d); } }
        _mm512_store_ps(out+y*B+x,a); _mm512_store_ps(out+y*B+x+16,b); _mm512_store_ps(out+y*B+x+32,c); _mm512_store_ps(out+y*B+x+48,d); } }
    long c=0; for(int y=0;y<cy;y+=2) for(int x=0;x<B;x+=2) c+=fabsf(no[y*B+x])>4*sqrtf(fmax2(vo[y*B+x],1e-9f)); bf[t]=(double)c/((cy+1)/2*(B/2)); }
  /* median of doubles, as numpy */
  double md; { double*q=malloc(8L*T); memcpy(q,bf,8L*T); for(int i=1;i<T;i++){ double x=q[i]; int j=i-1; while(j>=0&&q[j]>x){q[j+1]=q[j];j--;} q[j+1]=x; } md=T&1?q[T/2]:(q[T/2-1]+q[T/2])/2; free(q); }
  double lim=3*md+.005; if(lim<.01) lim=.01; int nb=0; for(int t=0;t<T;t++){ bad[t]=bf[t]>lim; nb+=bad[t]; } if((double)nb/T>.25) memset(bad,0,T);
  double g=bigmed(v,T,S,bad); if(!(g>1e-6)) g=1e-6; float gf=(float)g; double sq=sqrt(g); __m512d SQ=_mm512_set1_pd(sq),UN=_mm512_set1_pd(un),l=_mm512_set1_pd(-127),h=_mm512_set1_pd(127); __m512 GF=_mm512_set1_ps(gf),UD=_mm512_set1_ps(ud),hi=_mm512_set1_ps(127),z0=_mm512_setzero_ps();
  #define HALF(q) _mm512_cvtpd_epi32(_mm512_min_pd(h,_mm512_max_pd(l,_mm512_mul_pd(_mm512_div_pd(_mm512_cvtps_pd(q),SQ),UN))))
  for(int t=0;t<T;t++) for(int y=0;y<cy;y++){ i8*a=N+((size_t)t*SZ+y0+y)*SZ+x0,*d=D+((size_t)t*SZ+y0+y)*SZ+x0; if(bad[t]){ memset(a,0,B); memset(d,0,B); continue; } const float*p=n+t*S+y*B,*q=v+t*S+y*B;
    for(int x=0;x<B;x+=16){ __m256i e=HALF(_mm256_load_ps(p+x)),f=HALF(_mm256_load_ps(p+x+8)); _mm_storeu_si128((void*)(a+x),_mm512_cvtepi32_epi8(_mm512_inserti64x4(_mm512_castsi256_si512(e),f,1)));
      _mm_storeu_si128((void*)(d+x),_mm512_cvtepi32_epi8(_mm512_cvtps_epi32(_mm512_min_ps(hi,_mm512_max_ps(z0,_mm512_mul_ps(_mm512_div_ps(_mm512_load_ps(q+x),GF),UD)))))); } }
  free(n);free(v);free(A);free(I);free(bad);free(bf);free(bs); return gf; }
/* vet.stamps for one cube: (2R+1)^2 pixels around each place of the track, bilinear, in double precision as numpy did; places off the chip are 0 */
void stamps_c(const i8*C,int SZ,int T,int R,const double*q,double s,float*O){ int n=2*R+1; double Z[64*64];
  for(int k=0;k<T;k++){ double x=q[2*k],y=q[2*k+1]; int ix=(int)floor(x),iy=(int)floor(y); double u=x-ix,v=y-iy; int a=ix-R>0?ix-R:0,b=ix+R+2<SZ?ix+R+2:SZ,c=iy-R>0?iy-R:0,d=iy+R+2<SZ?iy+R+2:SZ; if(b-a<2||d-c<2) continue;
    memset(Z,0,sizeof(double)*(n+1)*(n+1)); for(int j=c;j<d;j++) for(int i=a;i<b;i++) Z[(j-iy+R)*(n+1)+i-ix+R]=C[((size_t)k*SZ+j)*SZ+i];
    float*o=O+(size_t)k*n*n; for(int j=0;j<n;j++) for(int i=0;i<n;i++){ const double*z=Z+j*(n+1)+i; o[j*n+i]=(float)(((1-v)*((1-u)*z[0]+u*z[1])+v*((1-u)*z[n+1]+u*z[n+2]))/s); } } }
