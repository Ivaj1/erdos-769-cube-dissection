// Two projections of the nonintegral subset of a section, in units 1/f.
#include <bits/stdc++.h>
using namespace std;
using Z=long long;
using Mask=uint64_t;
#ifdef NDEBUG
#error assertions required
#endif
struct Twins {
 int m,f,R,E,T,full;
 int a[10]{},sums[1024]{},events[4096]{};
 Mask edges[1024]{};
 int minadd[1024];
 int used=0,upper=0, best=99;
 struct Row {
    Mask pairs;
    int cost;
 };
 vector<Row> rows;
 static constexpr int limit=15000000;
 bool cut=false;
 void dfs(int t,int left,int live,Mask pairs){
    if(cut||++used>limit){cut=true;return;}
    live^=events[t];
    if(!left&&!live){
       int cost=(E*t+10000*R-1)/(10000*R);
       rows.push_back({pairs,cost});
       if(rows.size()>1500000)cut=true;
       return;
    }
    int ready=0;
    for(int b=left;b;b&=b-1){
       int j=__builtin_ctz(b);
       if(t+a[j]>upper)return;
       ready|=1<<j;
    }
    for(int p=ready;;p=(p-1)&ready){
       int v=p|live,h=sums[v];
       if(h&&h<=R&&h%f==0){
          for(int b=p;b;b&=b-1){
             int j=__builtin_ctz(b);events[t+a[j]]|=1<<j;
          }
          int next=t+1;
          if(minadd[left^p]>R-h)while(!events[next])++next;
          dfs(next,left^p,v,pairs|edges[v]);
          for(int b=p;b;b&=b-1){
             int j=__builtin_ctz(b);events[t+a[j]]^=1<<j;
          }
          if(cut)return;
       }
       if(!p)break;
    }
 }
 int run(){
    full=(1<<m)-1;
    upper=10000*R*T/E;
    assert(upper<4095);
    for(int v=1;v<=full;v++){
       int i=__builtin_ctz(v),w=v&(v-1);
       sums[v]=sums[w]+a[i];edges[v]=edges[w];
       for(int b=w;b;b&=b-1){
          int j=__builtin_ctz(b);
          edges[v]|=Mask(1)<<(j*(j-1)/2+i);
       }
    }
    minadd[0]=R+1;
    for(int v=1;v<=full;v++){
        minadd[v]=sums[v]%f?R+1:sums[v];
        for(int p=v;p;p&=p-1)minadd[v]=min(minadd[v],minadd[v^(p&-p)]);
    }
    dfs(0,full,0,0);
    if(cut)return 0;
    map<Mask,int> unique;
    for(auto &x:rows)if(!unique.count(x.pairs)||unique[x.pairs]>x.cost)unique[x.pairs]=x.cost;
    rows.clear();for(auto [g,b]:unique)rows.push_back({g,b});
    for(auto &x:rows)if(x.cost<best)for(auto &y:rows)
       if(!(x.pairs&y.pairs))best=min(best,max(x.cost,y.cost));
    return best;
 }
};
int main(){
 string line;int n=0,c=0,p=0,h=0;
 while(getline(cin,line)){
    istringstream in(line);
    Twins v{};int b,mask,w;
    in>>mask>>b>>v.f>>v.E;
    while(in>>w)v.a[v.m++]=w;
    assert(v.m<=10);
    v.R=b*v.f;
    v.T=b<=3?37:b<=5?35:b<=6?33:32;
    int r=v.run();
    n++;
    if(v.cut)c++;
    if(r>v.T)continue;
    if(r*10000>v.E)h++;
    cout<<mask<<" "<<b<<" "<<v.f<<" "<<max(v.E,r*10000);
    for(int i=0;i<v.m;i++)cout<<" "<<v.a[i];
    cout<<"\n";
    p++;
 }
 cerr<<n<<" "<<p<<" "<<c<<" "<<h<<"\n";
}
