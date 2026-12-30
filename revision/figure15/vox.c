// Orthographic voxel ray caster: occupancy (uint8, x fastest) -> per-pixel
// hit face (0 none, 1..6 = -x,+x,-y,+y,-z,+z), depth t, ambient-occlusion count.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
static int N; static unsigned char *V;
static inline int occ(int x,int y,int z){ if(x<0||y<0||z<0||x>=N||y>=N||z>=N) return 0; return V[(size_t)z*N*N+(size_t)y*N+x]; }
int main(int argc,char**argv){
  if(argc<9){fprintf(stderr,"vox in.raw N W H cx cy cz out.bin [mode]\n");return 1;}
  int mode= argc>9? atoi(argv[9]) : 0; double SCL= argc>10? atof(argv[10]) : 0.88;   // 0 = occupied voxels, 1 = cutaway solid textured by occupancy
  N=atoi(argv[2]); int W=atoi(argv[3]),H=atoi(argv[4]);
  double c[3]={atof(argv[5]),atof(argv[6]),atof(argv[7])};
  size_t n=(size_t)N*N*N; V=malloc(n); FILE*f=fopen(argv[1],"rb"); if(fread(V,1,n,f)!=n){return 2;} fclose(f);
  double cl=sqrt(c[0]*c[0]+c[1]*c[1]+c[2]*c[2]); for(int i=0;i<3;i++)c[i]/=cl;
  double d[3]={-c[0],-c[1],-c[2]};
  double up0[3]={0,0,1}; double r[3]={d[1]*up0[2]-d[2]*up0[1], d[2]*up0[0]-d[0]*up0[2], d[0]*up0[1]-d[1]*up0[0]};
  double rl=sqrt(r[0]*r[0]+r[1]*r[1]+r[2]*r[2]); for(int i=0;i<3;i++)r[i]/=rl;
  double u[3]={r[1]*d[2]-r[2]*d[1], r[2]*d[0]-r[0]*d[2], r[0]*d[1]-r[1]*d[0]};
  double ctr=N/2.0, S=N*SCL/(W/2.0);   // world units per pixel (cube diagonal fits)
  unsigned char *face=calloc((size_t)W*H,1), *ao=calloc((size_t)W*H,1); float *dep=calloc((size_t)W*H,4);
  for(int py=0;py<H;py++) for(int px=0;px<W;px++){
    double a=(px+0.5-W/2.0)*S, b=(H/2.0-(py+0.5))*S;
    double o[3]; for(int i=0;i<3;i++) o[i]=ctr+a*r[i]+b*u[i]-2.0*N*d[i];
    // intersect with box [0,N]^3
    double t0=-1e30,t1=1e30; int ok=1;
    for(int i=0;i<3;i++){ double ta=(0-o[i])/d[i], tb=(N-o[i])/d[i]; if(ta>tb){double s=ta;ta=tb;tb=s;} if(ta>t0)t0=ta; if(tb<t1)t1=tb; }
    if(t0>=t1) ok=0;
    size_t pi=(size_t)py*W+px; dep[pi]=1e30;
    if(!ok) continue;
    double t=t0+1e-9; double p[3]; for(int i=0;i<3;i++) p[i]=o[i]+t*d[i];
    int v[3],st[3]; double tm[3],td[3]; int lastax=-1;
    for(int i=0;i<3;i++){ v[i]=(int)floor(p[i]); if(v[i]<0)v[i]=0; if(v[i]>=N)v[i]=N-1;
      st[i]= d[i]>0?1:-1; double nb= d[i]>0? v[i]+1 : v[i]; tm[i]= t+(nb-p[i])/d[i]; td[i]=fabs(1.0/d[i]); }
    // entry face = axis of t0
    { double best=-1e30; for(int i=0;i<3;i++){ double ta=(0-o[i])/d[i], tb=(N-o[i])/d[i]; double e= ta<tb?ta:tb; if(e>best){best=e; lastax=i;} } }
    while(v[0]>=0&&v[1]>=0&&v[2]>=0&&v[0]<N&&v[1]<N&&v[2]<N){
      int h= mode==0 ? V[(size_t)v[2]*N*N+(size_t)v[1]*N+v[0]]
                     : !(v[0]>=N/2 && v[1]<N/2 && v[2]>=N/2);    // solid = cube minus the octant facing the camera
      if(h){
        int ax=lastax; int fid= ax*2 + (st[ax]>0?0:1) + 1;   // face normal opposite to step
        face[pi]=fid; dep[pi]=(float)t;
        int nrm[3]={0,0,0}; nrm[ax]=-st[ax];
        int e[3]={v[0]+nrm[0],v[1]+nrm[1],v[2]+nrm[2]}; int cnt=0;
        for(int a2=-1;a2<=1;a2++) for(int b2=-1;b2<=1;b2++){ if(!a2&&!b2) continue;
          int q[3]={e[0],e[1],e[2]}; int k=0; for(int i=0;i<3;i++){ if(i==ax) continue; q[i]+= (k==0?a2:b2); k++; }
          cnt+=occ(q[0],q[1],q[2]); }
        ao[pi]= mode==0 ? cnt : (V[(size_t)v[2]*N*N+(size_t)v[1]*N+v[0]] ? 1 : 0); break;
      }
      int ax= tm[0]<tm[1] ? (tm[0]<tm[2]?0:2) : (tm[1]<tm[2]?1:2);
      t=tm[ax]; v[ax]+=st[ax]; tm[ax]+=td[ax]; lastax=ax;
    }
  }
  FILE*g=fopen(argv[8],"wb"); fwrite(face,1,(size_t)W*H,g); fwrite(ao,1,(size_t)W*H,g); fwrite(dep,4,(size_t)W*H,g); fclose(g);
  // also print projection basis for the box overlay
  printf("%.9f %.9f %.9f %.9f %.9f %.9f %.9f %.9f %.9f %.9f\n",r[0],r[1],r[2],u[0],u[1],u[2],d[0],d[1],d[2],S);
  return 0;
}
