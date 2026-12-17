// Design simulation only. Independent episode clusters. No text, grades or model files.
#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <random>
#include <vector>
#include <iomanip>
using namespace std;
const int B=10000, J=9;
struct Sample {unsigned char ix[5]; signed char y[J][5];};
struct Summary{
 int ok=0,test=0,rej=0,neg=0,covered=0;
 double sum=0,sq=0,half=0;
};
struct Row {Summary h[J];int any=0,positive=0,all1=0,safe=0;double support=0,upper=0;};
int main(int argc,char**argv){
 int scenario=atoi(argv[1]); double delta=atoi(argv[2])/100.;
 mt19937_64 rng(1701+scenario*5000);
 auto u=[&](){return (rng()>>11)*0x1.0p-53;};
 double probs[][5]={{.3,.3,.3,.3,.3},{.02,.42,.05,.88,.30},{.02,.42,.01,.88,.30},{.3,.3,.3,.3,.3},{.3,.3,.3,.3,.3}};
 double share=scenario==4?.15:.60, common=scenario==4?.55:.20;
 int mult=scenario==3?2:1;
 vector<int> sizes={25,50,75,100,150,200,300,400,500,700,1000,1500,2000};
 if(scenario>2)sizes={100,200,400,700,1000};
 vector<Row> rows(sizes.size());vector<Sample> data(sizes.back());
 for(int trial=0;trial<B;trial++){
  int den[10]={},num[J][10]={},prev=0;
  for(size_t k=0;k<sizes.size();k++){
   int n=sizes[k];Row &r=rows[k];
   for(int i=prev;i<n;i++){
    Sample &s=data[i];double z=u(),shock=u();bool tied=u()<.45;
    for(int d=0;d<5;d++){
     int g=(tied?z:u())<probs[scenario][d],idx=2*d+g;
     den[idx]++;s.ix[d]=idx;
     // grade frequency mix .05/.60/.25/.10, mean-zero difficulty
     double grade=u(),diff=g?(grade<.05?-.08:grade<.65?.04:grade<.90?-.04:-.10):0;
     double shared=u();
     for(int m=0;m<3;m++){
      double v1=u()<common?shock:(u()<.2?shared:u()),v2=u()<share?v1:(u()<common?shock:(u()<.2?shared:u()));
      // Nested outcomes. Upper .04 invalid. On graded cases .08 gate hits lack support.
      int gate1=v1<.65,gate2=v2<.65+delta;
      int hit1=g?(v1<.35+diff):gate1,hit2=g?(v2<.35+diff+delta):gate2;
      int val[]={hit2,gate2-gate1,g*(hit2-hit1)};
      for(int h=0;h<3;h++){int j=m*3+h;num[j][idx]+=val[h];s.y[j][d]=val[h];}
     }
    }
   }
   prev=n;
   double fail=0,mx=0;
   for(int a=0;a<10;a++){double v=pow(1.-den[a]/double(n),n);fail+=v;mx=max(mx,v);}
   double bound=pow(max(0.,1-fail),10000);r.support+=bound;r.upper+=pow(1-mx,10000);r.safe+=bound>=.95;
   double p[J],est[J]={};bool valid[J]={};fill(p,p+J,1.);
   for(int j=0;j<J;j++){
    int h=j%3;double mu[10]={},w[10]={};bool ok=true;
    for(int a=0;a<10;a++){
     if(h==2 && !(a%2))continue;
     if(!den[a]){ok=false;break;}
     mu[a]=num[j][a]/double(den[a]);w[a]=(h==2?.2:.1)/den[a];est[j]+=mu[a]*(h==2?.2:.1);
    }
    if(!ok)continue;
    if(h==0)est[j]-=.5;
    double ss=0;
    for(int i=0;i<n;i++){
     double t=0;auto &s=data[i];
     for(int d=0;d<5;d++){int a=s.ix[d];t+=(s.y[j][d]-mu[a])*w[a];}
     ss+=t*t;
    }
    Summary &b=r.h[j];b.ok++;b.sum+=est[j];b.sq+=est[j]*est[j];
    double se=sqrt(ss*n/(n-1));
    if(se<1e-12)continue;
    valid[j]=true;b.test++;b.half+=1.95996398454*se;b.covered+=abs(est[j]-delta)<=1.95996398454*se;
    p[j]=erfc(abs(est[j])/se/sqrt(2.));
   }
   int ix[J]={0,1,2,3,4,5,6,7,8};sort(ix,ix+J,[&](int a,int b){return p[a]<p[b];});
   int count=0,hits=0,prim=0;
   for(int pos=0;pos<J;pos++){
    int j=ix[pos];if(p[j]>.05/(J-pos))break;
    count++;if(est[j]>0){r.h[j].rej++;hits++;prim+=j%3==0;}else r.h[j].neg++;
   }
   r.any+=count>0;r.positive+=hits>0;r.all1+=prim==3;
  }
 }
 cout<<setprecision(15);
 for(size_t i=0;i<sizes.size();i++){
  auto &r=rows[i];
  for(int j=0;j<J;j++){
   auto &b=r.h[j];double avg=b.sum/b.ok;
   cout<<scenario<<','<<delta<<','<<sizes[i]<<','<<sizes[i]*mult<<','<<j/3+1<<','<<j%3+1<<','<<b.ok<<','<<b.test<<','<<b.rej/double(B)<<','<<b.neg/double(B)<<','<<avg-delta<<','<<sqrt(max(0.,b.sq/b.ok-avg*avg))<<','<<b.covered/double(b.test)<<','<<b.half/b.test<<','<<r.any/double(B)<<','<<r.positive/double(B)<<','<<r.all1/double(B)<<','<<r.support/B<<','<<r.upper/B<<','<<r.safe/double(B)<<'\n';
  }
 }
}
