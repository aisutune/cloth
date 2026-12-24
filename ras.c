#include <math.h>
// tris: n*3*2 px coords (x right,y down), z: n*3 depth(optional), out id & bary
void ras(int n,const double*uv,const double*z,int W,int H,int*id,float*bc,float*zb){
 for(int t=0;t<n;t++){const double*p=uv+6*t;double x0=p[0],y0=p[1],x1=p[2],y1=p[3],x2=p[4],y2=p[5];
  double A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if(fabs(A)<1e-12)continue;
  int a=fmax(0,floor(fmin(x0,fmin(x1,x2)))),b=fmin(W-1,ceil(fmax(x0,fmax(x1,x2)))),c=fmax(0,floor(fmin(y0,fmin(y1,y2)))),d=fmin(H-1,ceil(fmax(y0,fmax(y1,y2))));
  for(int y=c;y<=d;y++)for(int x=a;x<=b;x++){double X=x+.5,Y=y+.5;
   double w0=((x1-X)*(y2-Y)-(x2-X)*(y1-Y))/A,w1=((x2-X)*(y0-Y)-(x0-X)*(y2-Y))/A,w2=1-w0-w1;
   if(w0<-1e-6||w1<-1e-6||w2<-1e-6)continue; long k=(long)y*W+x;
   if(z){float q=w0*z[3*t]+w1*z[3*t+1]+w2*z[3*t+2]; if(id[k]>=0&&q>=zb[k])continue; zb[k]=q;}
   id[k]=t;bc[2*k]=w0;bc[2*k+1]=w1;}}}
