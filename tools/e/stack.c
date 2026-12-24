#include <stdint.h>
#include <string.h>
#include <math.h>
/* direct sum: for each trial, sum N and D over bins at integer shifts. a,b: [nt][NG][NG]; tile corner x0,y0, size S */
void stack(const int16_t*a,const int16_t*b,int nt,int NG,int y0,int x0,int S,int nv,const int16_t*sx,const int16_t*sy,
           float scale,float dmin,float*best,int32_t*arg,double*hist){
  static _Thread_local int32_t n[256*256],d[256*256];
  for(int v=0;v<nv;v++){
    memset(n,0,4*S*S);memset(d,0,4*S*S);
    for(int k=0;k<nt;k++){
      int X=x0+sx[v*nt+k],Y=y0+sy[v*nt+k];
      int c0=X<0?-X:0,c1=X+S>NG?NG-X:S; if(c1<=c0)continue;
      for(int r=0;r<S;r++){ int yy=Y+r; if(yy<0||yy>=NG)continue;
        const int16_t*p=a+((size_t)k*NG+yy)*NG+X,*q=b+((size_t)k*NG+yy)*NG+X; int32_t*nn=n+r*S,*dd=d+r*S;
        for(int c=c0;c<c1;c++){nn[c]+=p[c];dd[c]+=q[c];}
      }}
    for(int i=0;i<S*S;i++){ if(d[i]<dmin)continue; float z=n[i]*scale/sqrtf((float)d[i]);
      if(z>best[i]){best[i]=z;arg[i]=v;}
      hist[0]+=1;hist[1]+=z;hist[2]+=(double)z*z; int h=(int)((z+20)*10); if(h<0)h=0; if(h>399)h=399; hist[3+h]+=1;}
  }}
