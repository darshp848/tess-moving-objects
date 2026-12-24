// All tracks of one tile at S/N floor or more (local maxima in 3x3 px, per track). Level 1 as in search2 of search/stack.c.
#include "../search/stack.c"
typedef struct { float x,y,z,d; int j; } hit;
long list3(const i8*N,const i8*D,int SZ,int nseg,const int*tb,int nl1,const int*l1seg,const i16*ds,const long*dsoff,
  int x0,int y0,int B,int nt,const int*e2,const i16*ex,float un,float ud,float dmin,const float*wt,const float*off,float floor_,hit*out,long cap){
  int*bx=malloc(16L*nl1); long*pos=malloc(sizeof(long)*nl1); long tot=0;
  for(int e=0;e<nl1;e++){ bx[4*e]=bx[4*e+1]=1<<20; bx[4*e+2]=bx[4*e+3]=-(1<<20); }
  for(long j=0;j<nt;j++) for(int s=0;s<nseg;s++){ int*b=bx+4*e2[j*nseg+s]; const i16*q=ex+2*(j*nseg+s);
    if(q[0]<b[0])b[0]=q[0]; if(q[1]<b[1])b[1]=q[1]; if(q[0]>b[2])b[2]=q[0]; if(q[1]>b[3])b[3]=q[1]; }
  for(int e=0;e<nl1;e++){ int*b=bx+4*e; b[2]=(b[2]-b[0]+B+31)/32*32; b[3]=b[3]-b[1]+B; pos[e]=tot; tot+=(long)b[2]*b[3]; }
  i16*SN=calloc(tot+64,2),*SD=calloc(tot+64,2); if(!SN||!SD) return -1;
  for(int e=0;e<nl1;e++){ int s=l1seg[e]; const int*c=bx+4*e; int w=c[2],h=c[3];
    for(int k=tb[s];k<tb[s+1];k++){ const i16*q=ds+2*(dsoff[e]+k-tb[s]);
      for(int r=0;r<h;r++){ int y=y0+c[1]+r+q[1]; if(y<0||y>=SZ) continue; int xs=x0+c[0]+q[0],a=xs<0?-xs:0,b=xs+w>SZ?SZ-xs:w; if(b<=a) continue;
        long o=((long)k*SZ+y)*SZ+xs; addrow(SN+pos[e]+(long)r*w+a,N+o+a,b-a); addrow(SD+pos[e]+(long)r*w+a,D+o+a,b-a); } } }
  long n=0; int P=B+2; float*Z=calloc(P*P,4),*W=calloc(P*P,4); float fu=sqrtf(ud)/un; int*a=malloc(4*B),*b=malloc(4*B);
  for(int j=0;j<nt;j++){
    for(int r=0;r<B;r++){ memset(a,0,4*B); memset(b,0,4*B);
      for(int s=0;s<nseg;s++){ int e=e2[(long)j*nseg+s]; const i16*q=ex+2*((long)j*nseg+s); const int*c=bx+4*e; long o=pos[e]+(long)(r+q[1]-c[1])*c[2]+(q[0]-c[0]); const i16*u=SN+o,*v=SD+o; for(int x=0;x<B;x++){a[x]+=u[x];b[x]+=v[x];} }
      float*z=Z+(r+1)*P+1,*w=W+(r+1)*P+1; for(int x=0;x<B;x++){ float g=b[x]; w[x]=g/ud; z[x]=g>=dmin*ud?(a[x]*fu/sqrtf(g+1e-6f)-off[0])*wt[j]:-99; } }
    for(int r=1;r<=B;r++) for(int x=1;x<=B;x++){ float*z=Z+r*P+x; float v=*z; if(v<floor_) continue;
      if(v<z[-1]||v<z[1]||v<z[-P]||v<z[P]||v<z[-P-1]||v<z[-P+1]||v<z[P-1]||v<z[P+1]) continue;
      if(n<cap){ out[n].x=x0+x-1; out[n].y=y0+r-1; out[n].z=v; out[n].d=W[r*P+x]; out[n].j=j; } n++; } }
  free(SN);free(SD);free(bx);free(pos);free(Z);free(W);free(a);free(b); return n; }
