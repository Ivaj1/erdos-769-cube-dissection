// Row projection test. A node allowance preserves inconclusive cases.
#include <bits/stdc++.h>
using namespace std;
using U=uint64_t;
int m,f,r[12],b[12],ct[1024],u,all,it,lim=150;
U idx[12],cn[64];
bool inspan(U A,int p){
  int base[10][10]={};
  for(U k=A;;k&=k-1){
     int t=k?ct[__builtin_ctzll(k)]:0;
     int x[10]={};for(int i=0;i<m;i++)x[i]=k?(t>>i&1):r[i]%p;
     for(int i=0;i<m;i++)if(x[i]){
        if(!base[i][i]){
           if(!k)return false;
           for(int j=i;j<m;j++)base[i][j]=x[j];
           break;
        }
        int d=x[i];
        for(int j=i;j<m;j++)x[j]=(x[j]*base[i][i]-d*base[i][j])%p;
     }
     if(!k)return true;
  }
}
bool check(U X,U Y){
  if(++it>lim)return true;
  // Strip rows ruling out all perpendicular partners for any tile.
  for(int round=0;round<4;round++){
     U old=X;
     for(int i=0;i<m;i++){
        U c=Y&idx[i];if(!c)return false;
        U bad=X;
        while(c&&bad){bad&=cn[__builtin_ctzll(c)];c&=c-1;}
        X&=~bad;
     }
     swap(X,Y);
     if(round>=2&&Y==old)break;
  }
  int e[10]={};
  for(int i=0;i<m;i++){
     for(U a:{X,Y}){
        U z=idx[i]&a;if(!z)return false;
        int common=all;
        for(;z;z&=z-1)common&=ct[__builtin_ctzll(z)];
        e[i]|=common;
     }
  }
  for(int i=0;i<m;i++)for(int j=0;j<m;j++)if(e[j]>>i&1)e[j]|=e[i];
  for(int i=0;i<m;i++)for(int j=0;j<i;j++)if((e[i]>>j&1)&&(e[j]>>i&1)&&r[i]!=r[j])return false;
  for(int k=0;k<u;k++)if(!inspan(X,b[k])||!inspan(Y,b[k]))return false;
  int best=-1;U a=0,z=0;
  for(int i=0;i<m;i++)for(int j=0;j<i;j++){
    U c=idx[i]&idx[j];U x=X&c,y=Y&c;
    if(x&&y){
       int n=__builtin_popcountll(x)*__builtin_popcountll(y);
       if(n>best)best=n,a=x,z=y;
    }
  }
  if(best>=0){
    if(check(X^a,Y))return true;
    if(X==Y)return false;
    return check(X,Y^z);
  }
  // For w in {-1,0,1}^m test weighted sums. If all X sums are
  // nonnegative and all Y nonpositive, only zero rows may be used.
  // Drop them and repeat on the reduced sets.
  if(m<=9){
    int end=1;for(int i=0;i<m;i++)end*=3;
    for(int n=1;n<end;n++){
      int pos=0,neg=0;
      for(int i=0,t=n;t;t/=3,++i){if(t%3==1)pos|=1<<i;if(t%3==2)neg|=1<<i;}
      if(!pos||!neg)continue;
      U xx=X,yy=Y;bool ok=true;
      for(U z=X;z;z&=z-1){
         int i=__builtin_ctzll(z);int d=__builtin_popcount(ct[i]&pos)-__builtin_popcount(ct[i]&neg);
         if(d<0){ok=false;break;}if(d>0)xx^=1ULL<<i;
      }
      if(!ok)continue;
      for(U z=Y;z;z&=z-1){
         int i=__builtin_ctzll(z);int d=__builtin_popcount(ct[i]&pos)-__builtin_popcount(ct[i]&neg);
         if(d>0){ok=false;break;}if(d<0)yy^=1ULL<<i;
      }
      if(ok&&(X!=xx||Y!=yy))return check(xx,yy);
    }
  }
  return true;
}
bool allow(int h){
  all=(1<<m)-1;u=0;int g=f;
  for(int p=2;p<=g;p++)if(g%p==0){
     b[u++]=p;while(g%p==0)g/=p;
  }
  int v=0;
  for(int a=1;a<=all;a++)if(__builtin_popcount(a)<=h){
     int s=0;for(int i=0;i<m;i++)if(a>>i&1)s+=r[i];
     if(s%f==0)ct[v++]=a;
  }
  if(v>=64)return true;
  fill(idx,idx+m,0);
  for(int a=0;a<v;a++){
     cn[a]=0;
     for(int i=0;i<m;i++)if(ct[a]>>i&1)idx[i]|=1ULL<<a;
     for(int i=0;i<v;i++)if(__builtin_popcount(ct[a]&ct[i])>=2)cn[a]|=1ULL<<i;
  }
  U A=(1ULL<<v)-1;
  it=0;
  return check(A,A);
}
int main(){
  map<pair<int,int>,int> best;
  vector<int> hits(12),tests(12);
  while(cin>>m>>f){
    for(int i=0;i<m;i++)cin>>r[i];
    int &cur=best[{m,f}];
    if(!cur)cur=7;
    if(m==5)continue;
    for(int h=2;h<cur;h++){
      if(h>m || (h*h>=m && (37-h*h)*(37-h*h)*(h-1)<h*(m-h)*(m-h)*(m-h)))break;
      tests[m]++;it=0;
      if(allow(h)){hits[m]+=it>lim;cur=h;break;}
    }
  }
  for(auto [p,h]:best)if(h<=6)cout<<p.first<<" "<<p.second<<" "<<h<<"\n";
  for(int i=4;i<=10;i++)cerr<<i<<" "<<tests[i]<<" "<<hits[i]<<"\n";
}