// Tiny map locator: SIFT-style features + brute-force match + robust homography. No dependencies.
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <algorithm>
#ifdef __wasm_simd128__
#include <wasm_simd128.h>
#endif
#define EX extern "C" __attribute__((visibility("default"),used))
struct Im{int w=0,h=0;std::vector<float>d;void set(int W,int H){w=W;h=H;d.resize((size_t)W*H);}float*r(int y){return d.data()+(size_t)y*w;}const float*r(int y)const{return d.data()+(size_t)y*w;}};
struct KP{float x,y,s,a,resp;uint8_t D[128];};
static void blur(const Im&a,Im&o,float sg){
  int R=(int)ceilf(sg*3.2f);if(R<1)R=1;std::vector<float>k(R+1);float S=0;for(int i=0;i<=R;i++){k[i]=expf(-i*i/(2*sg*sg));S+=i?2*k[i]:k[i];}for(auto&v:k)v/=S;
  int w=a.w,h=a.h;static Im t;t.set(w,h);std::vector<float>b(w+2*R);
  for(int y=0;y<h;y++){const float*p=a.r(y);for(int i=0;i<R;i++)b[i]=p[0];memcpy(&b[R],p,w*4);for(int i=0;i<R;i++)b[R+w+i]=p[w-1];float*q=t.r(y);const float*c=&b[R];
    for(int x=0;x<w;x++)q[x]=c[x]*k[0];for(int i=1;i<=R;i++){float ki=k[i];const float*l=c-i,*r=c+i;for(int x=0;x<w;x++)q[x]+=ki*(l[x]+r[x]);}}
  o.set(w,h);for(int y=0;y<h;y++){float*q=o.r(y);const float*c=t.r(y);for(int x=0;x<w;x++)q[x]=c[x]*k[0];
    for(int i=1;i<=R;i++){float ki=k[i];const float*l=t.r(std::max(0,y-i)),*r=t.r(std::min(h-1,y+i));for(int x=0;x<w;x++)q[x]+=ki*(l[x]+r[x]);}}
}
static void half(const Im&a,Im&o){o.set(a.w/2,a.h/2);for(int y=0;y<o.h;y++){const float*p=a.r(y*2);float*q=o.r(y);for(int x=0;x<o.w;x++)q[x]=p[x*2];}}
static void describe(const Im&g,float x,float y,float sig,float ang,uint8_t*out){
  float H[6][6][8];memset(H,0,sizeof H);float c=cosf(ang),s=sinf(ang),hw=3*sig,ih=1/hw;int R=(int)(hw*1.4142f*2.5f+.5f);R=std::min(R,std::max(g.w,g.h));int X=(int)lroundf(x),Y=(int)lroundf(y);
  for(int j=-R;j<=R;j++){int yy=Y+j;if(yy<1||yy>=g.h-1)continue;const float*p=g.r(yy),*u=g.r(yy-1),*d=g.r(yy+1);
    for(int i=-R;i<=R;i++){int xx=X+i;if(xx<1||xx>=g.w-1)continue;float dx=xx-x,dy=yy-y,rx=(c*dx+s*dy)*ih,ry=(-s*dx+c*dy)*ih;float bx=rx+2.5f,by=ry+2.5f;if(bx<=0||bx>=5||by<=0||by>=5)continue;
      float gx=p[xx+1]-p[xx-1],gy=d[xx]-u[xx],m=sqrtf(gx*gx+gy*gy);if(m<1e-7f)continue;float o=(atan2f(gy,gx)-ang)*(8/6.2831853f);while(o<0)o+=8;while(o>=8)o-=8;m*=expf(-(rx*rx+ry*ry)*.125f);
      int ix=(int)bx,iy=(int)by,io=(int)o;float fx=bx-ix,fy=by-iy,fo=o-io;io&=7;
      for(int a=0;a<2;a++)for(int b=0;b<2;b++){float v=m*(a?fy:1-fy)*(b?fx:1-fx);H[iy+a][ix+b][io]+=v*(1-fo);H[iy+a][ix+b][(io+1)&7]+=v*fo;}}}
  float v[128],n=0;int k=0;for(int a=1;a<5;a++)for(int b=1;b<5;b++)for(int o=0;o<8;o++){v[k]=H[a][b][o];n+=v[k]*v[k];k++;}
  n=.2f*sqrtf(n)+1e-9f;float L=0;for(float&q:v){q=std::min(q,n);L+=q;}for(int i=0;i<128;i++)out[i]=(uint8_t)std::min(15.f,sqrtf(v[i]/(L+1e-9f))*42.f+.5f);
}
static void sift(const Im&src,float s0,float ct,std::vector<KP>&K,int maxk,int wantOct=99){
  const int S=3;const float sg0=1.6f,kf=powf(2.f,1.f/S);Im G[S+3],D[S+2];Im base;blur(src,base,sqrtf(std::max(.01f,sg0*sg0-s0*s0)));float sc=1;struct C{float x,y,s,resp;};
  for(int o=0;o<wantOct&&std::min(base.w,base.h)>=24;o++,sc*=2){
    G[0]=base;for(int i=1;i<S+3;i++){float a=sg0*powf(kf,i-1),b=a*kf;blur(G[i-1],G[i],sqrtf(b*b-a*a));}
    int w=base.w,h=base.h;for(int i=0;i<S+2;i++){D[i].set(w,h);size_t n=(size_t)w*h;float*q=D[i].d.data();const float*a=G[i+1].d.data(),*b=G[i].d.data();for(size_t z=0;z<n;z++)q[z]=a[z]-b[z];}
    float pre=.5f*ct/S;
    for(int l=1;l<=S;l++)for(int y=6;y<h-6;y++){const float*p=D[l].r(y);for(int x=6;x<w-6;x++){float v=p[x];if(fabsf(v)<=pre)continue;bool mx=v>0,ok=true;
      for(int dl=-1;dl<=1&&ok;dl++)for(int dy=-1;dy<=1&&ok;dy++){const float*q=D[l+dl].r(y+dy)+x;for(int dx=-1;dx<=1;dx++){if(!dl&&!dy&&!dx)continue;if(mx?q[dx]>=v&&(q[dx]>v||dl<0):q[dx]<=v&&(q[dx]<v||dl<0)){ok=false;break;}}}
      if(!ok)continue;int X=x,Y=y,Z=l;float ox=0,oy=0,oz=0,val=0;bool conv=false;
      for(int it=0;it<5;it++){const float*c=D[Z].r(Y)+X,*u=D[Z].r(Y-1)+X,*d=D[Z].r(Y+1)+X,*a=D[Z-1].r(Y)+X,*b=D[Z+1].r(Y)+X;
        float gx=(c[1]-c[-1])*.5f,gy=(d[0]-u[0])*.5f,gz=(b[0]-a[0])*.5f,xx=c[1]+c[-1]-2*c[0],yy=d[0]+u[0]-2*c[0],zz=a[0]+b[0]-2*c[0],xy=(d[1]-d[-1]-u[1]+u[-1])*.25f,xz=(b[1]-b[-1]-a[1]+a[-1])*.25f,yz=(D[Z+1].r(Y+1)[X]-D[Z+1].r(Y-1)[X]-D[Z-1].r(Y+1)[X]+D[Z-1].r(Y-1)[X])*.25f;
        float A=yy*zz-yz*yz,B=xz*yz-xy*zz,C2=xy*yz-xz*yy,dt=xx*A+xy*B+xz*C2;if(fabsf(dt)<1e-18f)break;dt=-1/dt;
        ox=dt*(A*gx+B*gy+C2*gz);oy=dt*(B*gx+(xx*zz-xz*xz)*gy+(xy*xz-xx*yz)*gz);oz=dt*(C2*gx+(xy*xz-xx*yz)*gy+(xx*yy-xy*xy)*gz);
        if(fabsf(ox)<.5f&&fabsf(oy)<.5f&&fabsf(oz)<.5f){val=c[0]+.5f*(gx*ox+gy*oy+gz*oz);float tr=xx+yy,de=xx*yy-xy*xy;conv=de>0&&tr*tr*12<169*de&&fabsf(val)*S>=ct;break;}
        if(!(fabsf(ox)<50&&fabsf(oy)<50&&fabsf(oz)<50))break;X+=(int)lroundf(ox);Y+=(int)lroundf(oy);Z+=(int)lroundf(oz);if(Z<1||Z>S||X<6||Y<6||X>=w-6||Y>=h-6)break;}
      if(!conv)continue;float sg=sg0*powf(2.f,(Z+oz)/S);const Im&g=G[Z];float hi[36]={0};int R=(int)lroundf(4.5f*sg);float e=-1/(2*2.25f*sg*sg);
      for(int j=-R;j<=R;j++){int yy=Y+j;if(yy<1||yy>=h-1)continue;for(int i=-R;i<=R;i++){int xx=X+i;if(xx<1||xx>=w-1)continue;float gx=g.r(yy)[xx+1]-g.r(yy)[xx-1],gy=g.r(yy+1)[xx]-g.r(yy-1)[xx];int b=(int)lroundf(atan2f(gy,gx)*(36/6.2831853f));b=(b%36+36)%36;hi[b]+=sqrtf(gx*gx+gy*gy)*expf((i*i+j*j)*e);}}
      float t[36],M=0;for(int r=0;r<2;r++){for(int i=0;i<36;i++)t[i]=(hi[(i+34)%36]+hi[(i+2)%36])/16+(hi[(i+35)%36]+hi[(i+1)%36])/4+hi[i]*.375f;memcpy(hi,t,sizeof t);}for(float q:hi)M=std::max(M,q);
      for(int i=0;i<36;i++){float a=hi[(i+35)%36],b=hi[i],c=hi[(i+1)%36];if(b>a&&b>=c&&b>=.8f*M){KP k;k.a=(i+.5f*(a-c)/(a-2*b+c))*(6.2831853f/36);k.resp=fabsf(val);float fx=X+ox,fy=Y+oy;k.x=fx*sc;k.y=fy*sc;k.s=sg*sc;describe(g,fx,fy,sg,k.a,k.D);K.push_back(k);}}
    }}
    half(G[S],base);
  }
  if((int)K.size()>maxk){std::nth_element(K.begin(),K.begin()+maxk,K.end(),[](const KP&a,const KP&b){return a.resp>b.resp;});K.resize(maxk);}
}
/* ---- reference: n, then x,y (u16, 0.25 m units /?), size, angle, 64 bytes packed ---- */
static int RN=0;static std::vector<float>RX,RY,RS,RA;static std::vector<uint8_t>RD;static std::vector<KP>Q;static float OUT[16];static std::vector<float>IN_;
EX void*alloc(int n){return malloc(n);} EX void release(void*p){free(p);}
EX int load_ref(const uint8_t*b,int len){int n;memcpy(&n,b,4);if(4+(long)n*70>len)return 0;RN=n;RX.resize(n);RY.resize(n);RS.resize(n);RA.resize(n);RD.resize((size_t)n*128);
  for(int i=0;i<n;i++){const uint8_t*p=b+4+(size_t)i*70;uint16_t x,y;memcpy(&x,p,2);memcpy(&y,p+2,2);RX[i]=x*.375f;RY[i]=y*.375f;RS[i]=powf(2.f,p[4]/16.f);RA[i]=p[5]*(6.2831853f/256);for(int k=0;k<64;k++){RD[(size_t)i*128+k*2]=p[6+k]&15;RD[(size_t)i*128+k*2+1]=p[6+k]>>4;}}return n;}
static inline int dist(const uint8_t*a,const uint8_t*b){
#ifdef __wasm_simd128__
  v128_t s=wasm_i32x4_const(0,0,0,0),z=wasm_i16x8_const(0,0,0,0,0,0,0,0);
  for(int i=0;i<128;i+=16){v128_t p=wasm_v128_load(a+i),q=wasm_v128_load(b+i),d=wasm_v128_or(wasm_u8x16_sub_sat(p,q),wasm_u8x16_sub_sat(q,p));z=wasm_i16x8_add(z,wasm_i16x8_add(wasm_u16x8_extmul_low_u8x16(d,d),wasm_u16x8_extmul_high_u8x16(d,d)));}
  s=wasm_u32x4_extadd_pairwise_u16x8(z);return wasm_i32x4_extract_lane(s,0)+wasm_i32x4_extract_lane(s,1)+wasm_i32x4_extract_lane(s,2)+wasm_i32x4_extract_lane(s,3);
#else
  int s=0;for(int i=0;i<128;i++){int d=(int)a[i]-b[i];s+=d*d;}return s;
#endif
}
EX int features(const uint8_t*rgba,int w,int h,int maxk){Im g;g.set(w,h);for(int i=0;i<w*h;i++)g.d[i]=(rgba[i*4]*.299f+rgba[i*4+1]*.587f+rgba[i*4+2]*.114f)/255.f;Q.clear();sift(g,.7f,.012f,Q,maxk);return(int)Q.size();}
struct MT{int q,r;float w;};static std::vector<MT>M;static std::vector<int>B1,B2,BI;static int MP=0;
EX void match_begin(){MP=0;M.clear();}
// matches a slice of query points so that the page can show progress; returns how many are done
EX int match_step(int n){int e=std::min((int)Q.size(),MP+n);for(;MP<e;MP++){int b1=1<<30,b2=1<<30,bi=-1;const uint8_t*d=Q[MP].D;
    for(int i=0;i<RN;i++){int s=dist(d,&RD[(size_t)i*128]);if(s<b2){if(s<b1){if(bi>=0&&(fabsf(RX[i]-RX[bi])>40||fabsf(RY[i]-RY[bi])>40))b2=b1;b1=s;bi=i;}else if(fabsf(RX[i]-RX[bi])>40||fabsf(RY[i]-RY[bi])>40)b2=s;}}
    if(bi>=0&&b1<.80f*b2)M.push_back({MP,bi,1-(float)b1/b2});}return MP;}
static bool solve(double*A,double*b,int n){for(int c=0;c<n;c++){int p=c;for(int r=c+1;r<n;r++)if(fabs(A[r*n+c])>fabs(A[p*n+c]))p=r;if(fabs(A[p*n+c])<1e-12)return false;if(p!=c){for(int k=0;k<n;k++)std::swap(A[c*n+k],A[p*n+k]);std::swap(b[c],b[p]);}for(int r=0;r<n;r++)if(r!=c){double f=A[r*n+c]/A[c*n+c];for(int k=c;k<n;k++)A[r*n+k]-=f*A[c*n+k];b[r]-=f*b[c];}}for(int i=0;i<n;i++)b[i]/=A[i*n+i];return true;}
// returns inlier count; out: 9 numbers photo px -> world metres (x east from -12288, y south from 12288), then view scale
EX int locate(int w,int h){
  int n=(int)M.size();if(n<4)return 0;double best=0;double T[4]={0};float dg=hypotf(w,h);
  std::vector<uint8_t>used(n);
  for(int i=0;i<n;i++){const KP&q=Q[M[i].q];int r=M[i].r;double s=RS[r]/q.s,a=RA[r]-q.a,c=s*cos(a),d=s*sin(a),tx=RX[r]-(c*q.x-d*q.y),ty=RY[r]-(d*q.x+c*q.y);if(s*dg<500||s*dg>45000)continue;double tol=s*dg*.07,sc=0;
    for(int j=0;j<n;j++){const KP&p=Q[M[j].q];int z=M[j].r;double ex=c*p.x-d*p.y+tx-RX[z],ey=d*p.x+c*p.y+ty-RY[z];double e=(ex*ex+ey*ey)/(tol*tol);if(e<1){double ls=fabs(log2(RS[z]/p.s/s));double da=RA[z]-p.a-a;da-=6.283185307*round(da/6.283185307);if(ls<.6&&fabs(da)<.5)sc+=(1-e*.7);}}
    if(sc>best){best=sc;T[0]=c;T[1]=d;T[2]=tx;T[3]=ty;}}
  if(best<3)return 0;double s=hypot(T[0],T[1]);double cx=w*.5,cy=h*.5,ks=2/dg;
  // work in normalised photo coords u=(x-cx)*ks, world offset by its centre, scaled
  double wx=T[0]*cx-T[1]*cy+T[2],wy=T[1]*cx+T[0]*cy+T[3],kw=ks/s;double H[9]={T[0]/s,-T[1]/s,0,T[1]/s,T[0]/s,0,0,0,1};int cnt=0;
  for(int it=0;it<14;it++){double tol=it<3?.14:it<6?.08:it<9?.05:.03;bool proj=it>=5&&cnt>=10;int N=proj?8:6;double A[64]={0},b[8]={0};cnt=0;
    for(auto&m:M){const KP&q=Q[m.q];double u=(q.x-cx)*ks,v=(q.y-cy)*ks,X=(RX[m.r]-wx)*kw,Y=(RY[m.r]-wy)*kw,z=H[6]*u+H[7]*v+1;if(z<.2)continue;double ex=(H[0]*u+H[1]*v+H[2])/z-X,ey=(H[3]*u+H[4]*v+H[5])/z-Y,e=(ex*ex+ey*ey)/(tol*tol);if(e>=1)continue;
      double ls=fabs(log2(RS[m.r]/q.s/s));if(ls>1)continue;cnt++;double wt=(1-e)*(1-e)/z/z;double r1[8]={u,v,1,0,0,0,-u*X,-v*X},r2[8]={0,0,0,u,v,1,-u*Y,-v*Y};for(int i=0;i<N;i++){for(int j=0;j<N;j++)A[i*N+j]+=wt*(r1[i]*r1[j]+r2[i]*r2[j]);b[i]+=wt*(r1[i]*X+r2[i]*Y);}}
    if(cnt<4)return 0;if(proj){A[6*8+6]+=.02*cnt;A[7*8+7]+=.02*cnt;}for(int i=0;i<N;i++)A[i*N+i]+=1e-6;if(!solve(A,b,N))return 0;for(int i=0;i<6;i++)H[i]=b[i];H[6]=proj?b[6]:0;H[7]=proj?b[7]:0;}
  double N[9]={ks,0,-cx*ks,0,ks,-cy*ks,0,0,1},P[9];for(int i=0;i<3;i++)for(int j=0;j<3;j++){P[i*3+j]=0;for(int k=0;k<3;k++)P[i*3+j]+=H[i*3+k]*N[k*3+j];}
  for(int j=0;j<3;j++){OUT[j]=P[j]/kw+wx*P[6+j];OUT[3+j]=P[3+j]/kw+wy*P[6+j];OUT[6+j]=P[6+j];}
  // spread of distinct inliers guards against one repeated blob
  std::vector<std::pair<int,int>>cell;for(auto&m:M){const KP&q=Q[m.q];double z=OUT[6]*q.x+OUT[7]*q.y+OUT[8],X=(OUT[0]*q.x+OUT[1]*q.y+OUT[2])/z,Y=(OUT[3]*q.x+OUT[4]*q.y+OUT[5])/z;if(hypot(X-RX[m.r],Y-RY[m.r])*kw<.03)cell.push_back({(int)(q.x/dg*24),(int)(q.y/dg*24)});}
  std::sort(cell.begin(),cell.end());cell.erase(std::unique(cell.begin(),cell.end()),cell.end());OUT[9]=(float)cell.size();OUT[10]=(float)n;OUT[11]=(float)s;return cnt;}
EX float*out(){return OUT;}
#ifndef __wasm__
// native: build reference from gray float image (0.5 px per metre), thinning by grid
EX int build(const uint8_t*gray,int w,int h,int maxk,uint8_t*dst,float ct){Im g;g.set(w,h);for(size_t i=0;i<(size_t)w*h;i++)g.d[i]=gray[i]/255.f;std::vector<KP>K;sift(g,.7f,ct,K,1<<30);
  std::sort(K.begin(),K.end(),[](const KP&a,const KP&b){return a.resp>b.resp;});std::vector<KP>O;
  // keep the strongest few per cell, with cells sized to the feature
  std::vector<std::vector<uint8_t>>cnt(12);std::vector<int>cw(12);for(int o=0;o<12;o++){int c=std::max(40,(int)(40*powf(2.f,o)));cw[o]=w/c+2;cnt[o].assign((size_t)cw[o]*(h/c+2),0);}
  for(int pass=1;pass<=6;pass++)for(auto&k:K){if(k.resp<0||(int)O.size()>=maxk)continue;int o=std::min(11,std::max(0,(int)floorf(log2f(k.s/1.6f))));int c=std::max(40,(int)(40*powf(2.f,o)));uint8_t&n=cnt[o][(size_t)((int)k.y/c)*cw[o]+(int)k.x/c];if(n<pass*2){n++;O.push_back(k);k.resp=-1;}}
  int n=O.size();memcpy(dst,&n,4);for(int i=0;i<n;i++){uint8_t*p=dst+4+(size_t)i*70;auto&k=O[i];uint16_t x=(uint16_t)lroundf(k.x*2/.375f),y=(uint16_t)lroundf(k.y*2/.375f);memcpy(p,&x,2);memcpy(p+2,&y,2);p[4]=(uint8_t)std::min(255.f,log2f(k.s*2)*16+.5f);float a=k.a/6.2831853f;a-=floorf(a);p[5]=(uint8_t)((int)(a*256+.5f)&255);for(int q=0;q<64;q++)p[6+q]=k.D[q*2]|k.D[q*2+1]<<4;}return n;}
#endif
