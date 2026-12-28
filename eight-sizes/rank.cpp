#include <algorithm>
#include <array>
#include <vector>
#include <iostream>
#include <numeric>
#include <cassert>
using namespace std;
int m,f,limit;
int a[12],r[12],sumv[4096];
int cnt[12],sg[12],mx[12],cap[12],pr[12];
void test(){
  sg[m]++;
  int z=0,w=f;for(int i=0;i<m;i++){w=gcd(w,2*r[i]);z+=r[i]*r[i];}
  if(z%(w*f))return;
  vector<int> rows[12];
  bool shortrow=false;
  for(int j=1;j<(1<<m);j++){
    int i=__builtin_ctz(j);int p=sumv[j]=sumv[j^(1<<i)]+r[i];
    if(p%f)continue;
    int h=__builtin_popcount(j);if(h>limit)continue;
    if(h*h<=m)shortrow=true;
    for(int k=j;k;k&=k-1)rows[__builtin_ctz(k)].push_back(j);
  }
  if(!shortrow)return;
  for(int i=0;i<m;i++){
    bool ok=false;for(int x:rows[i]){for(int y:rows[i])if((x&y)==(1<<i)){ok=true;break;}if(ok)break;}
    if(!ok)return;
  }
  cap[m]++;
  // Test binary path span over a prime above 10^(10/2).
  constexpr int prime=1000003;
  int basis[11][11]={};int rank=0;
  for(int i=0;i<m;i++)for(int v:rows[i])if(__builtin_ctz(v)==i && rank<m){
    int w[11]={};for(int j=0;j<m;j++)w[j]=(v>>j)&1;
    for(int j=0;j<m;j++)if(w[j]){
      if(!basis[j][j]){
        for(int k=j;k<m;k++)basis[j][k]=w[k];
        rank++;break;
      }
      int a=w[j];
      for(int k=j;k<m;k++)w[k]=(int64_t(w[k])*basis[j][j]-int64_t(basis[j][k])*a)%prime;
    }
  }
  if(rank<m)return;
  // Every pair of covers must admit the required perpendicular separation.
  int all=(1<<m)-1; int nodes=0;
  auto pairable=[&](auto&&self,int seen, int pairs[12])->bool{
    if(seen==all||++nodes>1000)return true;
    int i=__builtin_ctz(all^seen);
    for(int v:rows[i]){
       int adj[12];
       for(int j=0;j<m;j++)adj[j]=pairs[j]|((v>>j&1)?v^(1<<j):0);
       bool ok=true;
       for(int j=0;j<m&&ok;j++){
         ok=false;
         for(int u:rows[j]){
           bool possible=true;
           for(int w=u;w;w&=w-1)if(adj[__builtin_ctz(w)]&u){possible=false;break;}
           if(possible){ok=true;break;}
         }
       }
       if(ok&&self(self,seen|v,adj))return true;
    }
    return false;
  };
  int zero[12]={};
  if(!pairable(pairable,0,zero))return;
  pr[m]++;
  cout<<m<<" "<<f;
  for(int j=0;j<m;j++)cout<<" "<<r[j];
  cout<<"\n";mx[m]=max(mx[m],f);
}
void rec(int i){
    if(i==m){test();return;}
    int j=i+1;while(j<m&&a[j]==a[i])j++;
    for(int k=i;k<=j;k++){
        for(int l=i;l<j;l++)r[l]=l<k?a[i]:f-a[i];
        rec(j);if(a[i]*2==f)break;
    }
}
int main(){
   while(cin>>m>>f){
     cnt[m]++;
     for(int i=0;i<m;i++)cin>>a[i];
     if(m==11)continue;
     limit=0;for(int j=1;j<=min(m,6);j++)if(j*j<=37&&(j==m||(m-j)*(m-j)*(m-j)<(37-j*j)*(37-j*j)))limit=j;
     rec(0);
   }
   for(int j=4;j<=10;j++)cerr<<j<<" "<<cnt[j]<<" signed "<<sg[j]<<" perpendicular "<<cap[j]<<" pairable "<<pr[j]<<" max "<<mx[j]<<"\n";
}
