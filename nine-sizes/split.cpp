#include<bits/stdc++.h>
#include <algorithm>
#include <numeric>
#include <iostream>
#include <cassert>
#include <cstdint>
namespace moment {
#define main skipMain
#include "moment.cpp"
#undef main
}
#include <bitset>
// Finite extension by a planar section with at most thirteen new squares.
#include <algorithm>
#include <array>
#include <sstream>
#include <cassert>
#ifdef NDEBUG
#error Assertions are required
#endif
#include <cstdint>
#include <functional>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <vector>
using namespace std;
using Z=int64_t;
using Wide=__int128_t;
using Sizes=vector<Z>; // Q, ordered inner sides
template<class T> T sq(T a){return a*a;}
template<class T> T cube(T a){return a*a*a;}
static constexpr int H=10;
struct Row{
    int v[H]={}; Z rhs=0; int total=0;
};
using Vec=array<Z,H>;
Z det(const Vec m[],int n){
    if(n==1)return m[0][0];
    if(n==2)return m[0][0]*m[1][1]-m[0][1]*m[1][0];
    if(n==3)return m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])
               +m[0][1]*(m[1][2]*m[2][0]-m[1][0]*m[2][2])
               +m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]);
    Z out=0;
    for(int j=0;j<n;j++){
        Vec tmp[H];
        for(int i=1;i<n;i++)
            for(int z=0;z<n;z++)if(z!=j)tmp[i-1][z-(z>j)]=m[i][z];
        out+=(j%2?-1:1)*m[0][j]*det(tmp,n-1);
    }
    return out;
}
int mode=-1;int needLater[2000];
int halves=-1;
int K=47;
int target=6;
static int maxSquare(int left){int i=0;while(cube(i+1)<=sq(left))++i;return i;}
set<Z> residues(const Sizes& a) {
    set<Z> out;
    function<void(int,Z,int)> add=[&](int i,Z rem,int free){
        if(i==(int)a.size()){out.insert(rem);return;}
        for(;free>=0 && rem>0;rem-=a[i],--free)add(i+1,rem,free);
    };
    add(1,a[0],K-1);return out;
}
bool compat(const Row &a,const Row &b,int l){
    Z delta=0;bool neg=false,pos=false;
    for(int i=0;i<l;i++){
        delta+=a.v[i]*b.rhs-b.v[i]*a.rhs;
        neg|=delta<0;pos|=delta>0;
    }
    return neg&&pos;
}
static Z numSystems=0,numPos=0,numArea=0;
struct Anchor{
    Sizes base;
    Z cross=100000;
    vector<Sizes> list;
    int lower=47;
    void append(const Sizes& n,Z area){
        cross=min(cross,area);
        int k=accumulate(n.begin()+1,n.end(),0);
        lower=min(lower,k);
        // Keep only componentwise minimal lower bounds, independently of area.
        for(auto&v:list){bool sub=true;for(int j=1;j<n.size();j++)if(v[j]>n[j])sub=false;if(sub)return;}
        list.push_back(n);
    }
    bool fits(const Sizes& s,const Sizes& lowerBounds)const{
        Z q=s[0],fac=q/base[0];
        assert(q%base[0]==0);
        for(auto&u:list){
            Z vol=0;int cnt=0;bool ok=true;
            int k=1;
            for(int j=1;j<s.size();j++){
                Z m=lowerBounds[j];
                if(k<base.size() && s[j]==fac*base[k]){m=u[k];++k;}
                cnt+=m;vol+=m*cube(s[j]);
                if(cnt>cube(q/s[j])){ok=false;break;}
            }
            if(ok&&vol<=cube(q)&&cnt<=K)return true;
        }
        return false;
    }
};
map<Sizes,Anchor> loadAnchors(){
    ifstream f("tri.txt");assert(f.good());
    map<Sizes,Anchor> out;
    string line;
    while(getline(f,line)){
        stringstream in(line);
        Z q,c,a,b;in>>q>>c;
        Sizes key{q},n{0};
        while(in>>a>>b){key.push_back(a);n.push_back(b);}
        out[key].base=key;out[key].append(n,c);
    }
    return out;
}
using States=map<Sizes,Sizes>;
void join(States& all,const Sizes& s,const Sizes& n){
    auto [it,ok]=all.emplace(s,n);
    if(!ok)for(int j=1;j<n.size();j++)it->second[j]=min(n[j],it->second[j]);
}

#include <algorithm>
#include <iostream>
#include <fstream>
#include <array>
#include <vector>
#include <cassert>
#include <set>
#include <map>
#include <cmath>
#include <numeric>
using namespace std;
using Z=int64_t;
using W=__int128_t;
constexpr int M=11;
struct Rec{
  int f=1,m=0;
  int r[M]{};
};
vector<Rec> pool;
void init(){
  ifstream fin("rank.txt");assert(fin.good());
  Rec z;
  while(fin>>z.m>>z.f){
    for(int i=0;i<z.m;i++)fin>>z.r[i];
    pool.push_back(z);
  }
}
struct Choice{
   int m,c,f,score;
   int a[M];
};
int sc[12][7];
void warm(){
 for(int i=1;i<12;i++)for(int h=1;h<=6;h++){
   int n=i-h;
   sc[i][h]=h*h;
   if(n>0)while((sc[i][h]-h*h)*(sc[i][h]-h*h)<=n*n*n)sc[i][h]++;
 }
}
struct Gen{
 int T,c,m,f,R,hi,allowed,bound[M+1]{};
 int z[M]{},x[M]{};
 int sumv[1<<M]{};
 int msk[1<<M]{};
 int enough[1<<M]{};
 long long ct[12][9]{};
 vector<Choice> possibilities;
 int cost;
 bool solver(int A){
    int n=1<<m;
    int mx=0;
    bool shortrow=false,touch=false;
    int possible[1<<M],cover[1<<M]={};
    int count=0;
    for(int j=1;j<n;j++){
      int t=sumv[j]=sumv[j&(j-1)]+x[__builtin_ctz(j)];
      if(t>R||t%f)continue;
      int h=__builtin_popcount(j);if(h>6||sc[m][h]>T||h*h*R>T*t)continue;
      if(h*h<=m)shortrow=true;
      if(t==R)touch=true;
      mx=max(mx,t);
      possible[count++]=j;
      for(int v=j;v;v&=v-1)cover[__builtin_ctz(v)]++;
    }
    // Integrating each line gives A. P <= T/W, not necessarily <= c.
    if(!shortrow||!touch||cost*Z(A)>Z(10000)*T*R*mx)return false;
    for(int j=0;j<m;j++)if(cover[j]<2)return false;
    ct[m][2]++;
    // For a fixed square, the horizontal and vertical partner sets are disjoint.
    for(int i=0;i<m;i++){
      int b=1<<i,all=n-1-b;
      for(int v=all;;v=(v-1)&all){msk[v]=0;if(!v)break;}
      for(int k=0;k<count;k++)if(possible[k]&b)msk[possible[k]^b]=1;
      int ne=0;
      for(int v=0;v<n;v++)if(!(v&b)){
        if(!msk[v])for(int p=v;p;p&=p-1)if(msk[v^(p&-p)]){msk[v]=1;break;}
        // No hit set may have weight < x[i].
        if(msk[v]){
          bool ok=true;
          for(int u=v;u;u=(u-1)&v)if(sumv[u]<x[i] && !msk[v^u]){ok=false;break;}
          if(ok)enough[ne++]=v;
        }
      }
      bool ok=false;
      for(int j=0;j<ne&&!ok;j++)for(int k=0;k<j;k++)if(!(enough[j]&enough[k])){ok=true;break;}
      if(!ok)return false;
    }
    ct[m][3]++;
    return true;
 }
 void lift(int i,int area,int energy,int distinct=0){
    if(i==m){
      ct[m][0]++;
      if(area%(f*f))return;
      ct[m][1]++;
      cost=energy;
      for(int j=0;j<m;j++)x[j]=z[j];
      sort(x,x+m,greater<int>());
      if(!solver(area))return;
      Choice a{m,c,f,energy,{}};
      copy(x,x+m,a.a);
      possibilities.push_back(a);
      return;
    }
    int left=m-i-1;
    int start=pat.r[i];
    if(i&&pat.r[i-1]==start)start=z[i-1];
    for(int t=start;t<R;t+=f){
      int nd=distinct+(!i||z[i-1]!=t); if(nd+bound[i+1]>allowed)break;
      int a=area+t*t;if(a>R*R)break;
      int e=energy+10000*R/t;
      Z h=T*10000-e;
      if(h<0||W(R*R-a)*h*h<W(left*left*left)*100000000*R*R)continue;
      z[i]=t;lift(i+1,a,e,nd);
    }
 }
 Rec pat;
 void run(int T0,int c0,int e0){
    allowed=e0;
    T=T0;c=c0;
    for(auto&p:pool){
       m=p.m;f=p.f;R=c*f;pat=p;
       if(m*m*m>T*T)continue;
       if(m==5)continue;
       if(m==4){
         // All squares equal and twice the side is integral.
         for(int t=c;t<=c;t++)if(c%2){
           Choice a{m,c,f,4*(10000*R/t),{t,t,t,t}};
           if(a.score<=T*10000)possibilities.push_back(a);
         }
         continue;
       }
       bound[m]=0;for(int j=m-1;j>=0;j--)bound[j]=bound[j+1]+(!j||pat.r[j]!=pat.r[j-1]);
       if(bound[0]<=allowed)lift(0,0,0);
    }
 }
};


namespace Pl {
#ifndef SCREEN
#define SMALL
#endif
// Exact filters for integer-box cube inventories, using line and layer counts.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
using Z=int64_t;
#ifdef NDEBUG
#error Assertions are required
#endif
constexpr int R=14;
using Row=array<int,R>;
using Rows=vector<Row>;
using Mask=uint64_t;
struct Test{
    int q,r;
    Row s,n;
    Rows lines;
    map<Row,bool> cached;
    void enumerate(int d,const Row& m,int i,int rem,int num,Row& w,Rows& result){
        if(!rem){for(int j=i;j<r;j++)w[j]=0;result.push_back(w);return;}
        if(i==r)return;
        int a=s[i],step=(d==1?a:a*a),mx=q/a;
        if(d==2)mx*=mx;
        int hi=min({rem/step,mx-num,m[i]});
        int lo=(i==r-1?rem/step:0);
        for(int x=lo;x<=hi;x++){
            w[i]=x;
            enumerate(d,m,i+1,rem-x*step,num+x,w,result);
        }
    }
    Rows choices(int d,const Row&m){
        Rows ans;Row v{};
        enumerate(d,m,0,d==1?q:q*q,0,v,ans);
        return ans;
    }
    bool residue(const Row& m,Rows& list,bool plane=false){
        if(list.empty())return false;
        int times=0;
        for(;;){
            size_t previous=list.size();
            array<Mask,R> allowed{};
            for(int i=0;i<r;i++){
                Mask values=0;
                for(auto&h:list)values|=Mask(1)<<h[i];
                int base=q/s[i];
                bool longClass=q%s[i]!=0;
                Mask possible=1;
                // Each class contains base or base+1 layers summing to m[i].
                for(int k=1;k<=base+longClass;k++){
                    Mask next=0;
                    for(Mask bits=values;bits;bits&=bits-1){
                        int j=__builtin_ctzll(bits);
                        next|=possible<<j;
                        if(k>=base && j<=m[i] && (possible>>(m[i]-j)&1))
                            allowed[i]|=Mask(1)<<j;
                    }
                    if(k>=base && !(next>>m[i]&1))return false;
                    possible=next;
                }
            }
            list.erase(remove_if(list.begin(),list.end(),[&](const Row& x){
                for(int i=0;i<r;i++)if(!(allowed[i]>>x[i]&1))return true;
                return false;
            }),list.end());
            if(list.empty())return false;
            if(previous==list.size()||++times==5)break;
        }
        // All linear functionals of the mean must lie between extrema.
        for(int mask=1;mask<(1<<r);mask++)for(int w=0;w<2;w++){
            #ifdef LOWER_BOARDS
            if(plane&&(w||__builtin_popcount(mask)>1))continue;
#else
            if(plane)continue;
#endif
            Row wt{};
            int target=0;
            for(int i=0;i<r;i++)if(mask>>i&1){
                wt[i]=w?s[i]:1;
                target+=s[i]*m[i]*wt[i];
            }
            bool le=false,ge=false;
            for(auto& h:list){
                int z=0;
                for(int i=0;i<r;i++)z+=h[i]*wt[i];
                le|=int64_t(z)*q<=target;ge|=int64_t(z)*q>=target;
                if(le&&ge)break;
            }
            if(!(le&&ge))return false;
        }
        return true;
    }
    // A state stores future expirations as a sorted list (end*r + index),
    // repeated once per active tile, followed separately by the unused totals.
    using Pending=vector<int>;
    using State=pair<Row,Pending>;
    bool place(const Row& stock,const Rows& opts,int limit){
        int steps=0;
        set<State> bad;
        auto visit=[&](auto&& self,int t,const Row& left,const Pending& events)->bool{
            if(t==q)return events.empty()&&left==Row{};
            if(++steps>limit)return true; // conservative acceptance of timeouts
            Row key=left;
            key[0]+=48*t;
            if(bad.count({key,events}))return false;
            Row live{};
            for(int z:events)live[z%r]++;
            for(auto &h:opts){
                Row rest{};
                bool ok=true;
                for(int i=0;i<r;i++){
                    int delta=h[i]-live[i];
                    rest[i]=left[i]-delta;
                    if(delta<0||rest[i]<0||(delta && t+s[i]>q)){ok=false;break;}
                }
                if(!ok)continue;
                Pending all(events);
                for(int i=0;i<r;i++)if(h[i]>live[i])
                    all.insert(all.end(),h[i]-live[i],(t+s[i])*r+i);
                sort(all.begin(),all.end());
                int next=all.front()/r;
                all.erase(all.begin(),lower_bound(all.begin(),all.end(),(next+1)*r));
                if(self(self,next,rest,all))return true;
            }
            bad.insert({key,events});
            return false;
        };
        return visit(visit,0,stock,{});
    }
    bool planar(const Row& v){
        auto it=cached.find(v);
        if(it!=cached.end())return it->second;
        Rows w;
        for(const auto& h:lines){
            bool ok=true;
            for(int i=0;i<r;i++)if(h[i]>v[i]){ok=false;break;}
            if(ok)w.push_back(h);
        }
        #ifdef DEEP
        return cached[v]=line_cover(2,v,w)&&residue(v,w,true)&&place(v,w,100000);
#else
        return cached[v]=line_cover(2,v,w)&&residue(v,w,true)&&place(v,w,250);
#endif
    }
#ifdef SMALL
    // For small boards also try to tile the square directly.
    // Keyed by nonzero (side,count) entries, independent of global labels.
    bool planar_small(const Row& v){
        static map<vector<int>,bool> memo;
        static int qq=-1;if(qq!=q){memo.clear();qq=q;}
        vector<int> key{q};
        vector<pair<int,int>> items;
        for(int i=0;i<r;i++)if(v[i]){
            key.push_back(s[i]);key.push_back(v[i]);key.push_back((mask>>i)&1);items.emplace_back(s[i],v[i]);
        }
        auto it=memo.find(key);
        if(it!=memo.end())return it->second;

#ifndef LOWER_BOARDS
        if(!planar(v))return memo[key]=false;
#endif
        vector<int> skyline(q);
#ifdef DEEP
        int budget=20000;
#else
        int budget=200;
#endif
        auto fillSquare=[&](auto&& self,int count)->bool{
            if(!count || --budget<0)return true;
            auto origin=min_element(skyline.begin(),skyline.end());
            auto last=origin;
            while(last!=skyline.end() && *last==*origin)++last;
            int y=*origin;
            if(q<=64){
                Mask can=1;
                for(auto [a,b]:items)for(int j=0;j<b;j++)can|=can<<a;
                for(int x=0;x<q;){
                    int p=x++;while(x<q&&skyline[x]==skyline[p])++x;
                    int t=q-skyline[p];
                    if(t<64 && !(can>>t&1))return false;
                    if((p==0||skyline[p-1]>skyline[p])&&(x==q||skyline[x]>skyline[p])){
                        if(x-p<64 && !(can>>(x-p)&1))return false;
                        if(x-p<last-origin){origin=skyline.begin()+p;last=skyline.begin()+x;y=*origin;}
                    }
                }
            }
            for(auto& [a,b]:items)if(b && y+a<=q && a<=last-origin){
                --b;
                fill(origin,origin+a,y+a);
                bool ok=self(self,count-1);
                ++b;
                fill(origin,origin+a,y);
                if(ok)return true;
            }
            return false;
        };
        int num=0;
        for(int m:v)num+=m;
#ifdef LOWER_BOARDS
        return memo[key]=fillSquare(fillSquare,num)&&planar(v);
#else
        return memo[key]=fillSquare(fillSquare,num);
#endif
    }
#endif
    int mask=0;
    bool contains(const Row&v,const Row&w){
        for(int i=0;i<r;i++)if(v[i]<w[i])return false;
        return true;
    }
    bool line_cover(int D,const Row& stock,const Rows& list){
        // The three sets of other tiles met by parallel lines through a
        // fixed tile, one set per direction, are pairwise disjoint.
        for(int i=0;i<r;i++)if(stock[i]){
            int mincnt[R];fill(mincnt,mincnt+r,100);
            for(const auto&v:list)if(v[i])
                for(int j=0;j<r;j++)mincnt[j]=min(mincnt[j],v[j]);
            for(int j=0;j<r;++j){
                Z a=s[i],b=min(s[i],s[j]);
                if(D==3){a*=a;b*=b;}
                if(D*a*(mincnt[j]-(i==j))>b*(stock[j]-(i==j)))return false;
            }
        }
        return true;
    }
    bool line_checks(){
        for(int i=0;i<r;i++){
            int a=q/s[i],b=(q+s[i]-1)/s[i];
            Mask vals=0;
            for(const auto&v:lines)vals|=Mask(1)<<v[i];
            if(vals<2)return false;
            Mask reach=1,goal=Mask(1)<<n[i];
            for(int t=1;t<=b*b;t++){
                Mask next=0;
                for(Mask bits=vals;bits;bits&=bits-1)next|=reach<<__builtin_ctzll(bits);
                if((t==a*a||t==a*b||t==b*b)&&!(next&goal))return false;
                if(next==reach){if(!(next&goal))return false;break;}
                reach=next;
            }
        }
        // Coordinate-line means in three dimensions.
        for(int sel=1;sel<(1<<r);sel++)for(int w=0;w<2;w++){
#ifdef SCREEN
            if(__builtin_popcount(sel)>2)continue;
#endif
            Z target=0;
            for(int j=0;j<r;j++)if(sel>>j&1)target+=Z(n[j])*s[j]*s[j]*(w?s[j]:1);
            bool lo=false,hi=false;
            for(auto&v:lines){
                int z=0;
                for(int bits=sel;bits;bits&=bits-1){
                    int j=__builtin_ctz(bits);
                    z+=v[j]*(w?s[j]:1);
                }
                lo|=Z(z)*q*q<=target;hi|=Z(z)*q*q>=target;
                if(lo&&hi)break;
            }
            if(!lo||!hi)return false;
        }
        return true;
    }
    int classify(){
        auto allLines=choices(1,n);
        Rows oldLines;
        for(auto&v:allLines){
            bool fresh=false,old=false;
            for(int j=0;j<r;j++)if(v[j]){
                if(mask>>j&1)old=true;else fresh=true;
            }
            if(old)lines.push_back(v);
            if(!fresh)oldLines.push_back(v);
        }
        if(!line_cover(3,n,lines)||!line_checks())return 0;
#ifdef SCREEN
        return 3;
#endif
        Rows cross;
        for(auto&v:oldLines)for(auto&w:oldLines)for(int j=0;j<r;j++)if(v[j]&&w[j]){
            Row h{};
            for(int k=0;k<r;k++)h[k]=v[k]+w[k]-(k==j);
            if(contains(n,h))cross.push_back(h);
        }
        Rows planes;
        for(auto&v:choices(2,n)){
            for(auto&h:cross)if(contains(v,h)){
                planes.push_back(v);break;
            }
        }
        if(!residue(n,planes))return 0;
        Rows rest;
#ifdef SMALL
        for(auto& v:planes)if(planar_small(v))rest.push_back(v);
#else
        for(auto& v:planes)if(planar(v))rest.push_back(v);
#endif
        if(!residue(n,rest))return 1;
        #ifdef DEEP
        if(!place(n,rest,500000))return 2;
#else
        if(!place(n,rest,50000))return 2;
#endif
        return 3;
    }
};

int checks=0;
struct PlaneCheck{
    Test t{};
    Row cap,need;
    int extra=0,Kleft;
    vector<int> old;
    map<pair<int,int>,int> unknown;
    bool fit(int idx,int rem,int left){
        if(++steps>12000)return true;
        if(idx==old.size()){
           if(rem||left<0)return false;
           return test();
        }
        int i=old[idx],s=t.s[i];
        int hi=min({cap[i]+left,(t.q/s)*(t.q/s),rem/(s*s)});
        int lo=idx+1==old.size()?hi:0;
        for(int n=lo;n<=hi;n++){
            t.n[i]=n;
            if(fit(idx+1,rem-s*s*n,left-max(0,n-cap[i])))return true;
        }
        return false;
    }
    int steps=0;
    bool test(){
        int n=0;
        for(int i=0;i<t.r;i++){
           n+=t.n[i];if(n>sq(t.q/t.s[i]))return false;
        }
        checks++;
        Rows only;
        t.lines.clear();t.cached.clear();
        for(auto& row:t.choices(1,t.n)){
           bool fresh=false,orig=false;
           for(int i=0;i<t.r;i++)if(row[i]){
                if(t.mask>>i&1)orig=true;else fresh=true;
           }
           if(orig)t.lines.push_back(row);
           if(!fresh)only.push_back(row);
        }
        // One row and one column of initial tiles, intersecting at a tile.
        bool has=false;
        for(auto&h:only)for(auto&k:only)for(int j=0;j<t.r;j++)if(h[j]&&k[j]){
            bool ok=true;
            for(int i=0;i<t.r;i++)if(h[i]+k[i]-(i==j)>t.n[i])ok=false;
            has|=ok;
        }
        return has&&t.planar_small(t.n);
    }
    bool run(const Sizes&s,const Sizes&n,const Anchor&A,const Sizes&prior){
        t.r=s.size()-1;t.q=s[0];int fac=t.q/A.base[0],u=t.q/prior[0];
        assert(t.r<R&&t.q<=10000);
        int j=1,k=1,num=0,rem=t.q*t.q;
        for(int i=0;i<t.r;i++){
            t.s[i]=s[i+1];cap[i]=n[i+1];
            if(j<A.base.size()&&s[i+1]==fac*A.base[j]){t.mask|=1<<i;cap[i]=0;++j;}
            if(k<prior.size()&&s[i+1]==u*prior[k]){
              old.push_back(i);k++;
            }else{
              t.n[i]=n[i+1];rem-=sq(t.s[i])*t.n[i];
            }
        }
        assert(j==A.base.size()&&k==prior.size());
        // For each base entry allow a simultaneous increase in required stock.
        // Count actual maxima via an independent pass over base inventories.
        for(auto&lower:A.list){
           int num=0,k=1;
           for(int i=0;i<t.r;i++){
                if(t.mask>>i&1)cap[i]=lower[k++];
                num+=cap[i];
           }
           if(num<=K&&fit(0,rem,K-num))return true;
        }
        return false;
    }
};

}
using Pl::PlaneCheck;
// Additional screens independent of which path discovered the support.
struct LiftReq{
 int f,c,m,cost,s[11]{},n[11]{},k=0,opts;
};
struct NeedMask{
 uint64_t mask;
 int minT;
};
int seedIndex,Q0,delta;
int finalok[2000], extendok[2000], counts[13][60];
vector<LiftReq> lifts;
struct Level{
 int d;
 int known;
 vector<LiftReq> need;
};
vector<Level> algo[2000];
int enabled=1;
long long supportMiss=0,divMiss=0;
void readExtra(int idx,const Anchor&A){
 seedIndex=idx;Q0=A.base[0];delta=Q0-A.base.back();
 ifstream in("remaining.txt");string l;
 while(getline(in,l)){
   stringstream z(l);int i,x;z>>i;
   if(i!=idx)continue;
   while(z>>x){assert(x<2000);finalok[x]=1;for(int p=Q0;p<=x;p+=Q0)if(x%p==0)extendok[p]=1;}
 }
 assert(extendok[Q0]);
 ifstream cc("thresholds.txt");int m,f,lo;
 while(cc>>m>>f>>lo)counts[m][f]=lo;
 ifstream is("exact.txt");assert(is.good());
 while(getline(is,l)){
   LiftReq t{};int x;stringstream st(l);st>>t.opts>>t.c>>t.f>>t.cost;
   while(st>>x){
     if(!t.k||t.s[t.k-1]!=x)t.s[t.k++]=x;
     t.n[t.k-1]++;t.m++;
   }
   if(!counts[t.m][t.f])continue;
   t.cost=max(counts[t.m][t.f],(t.cost+9999)/10000);
   lifts.push_back(t);
 }
 for(int Q=1;Q<2000;Q++)if(finalok[Q]){
    int gap=Q/Q0;
    for(int d=gap;d>=2;d--)if(gap%d==0){
       int cap=delta*(gap/d);
       Level lev{d,cap<=3?37:cap<=5?35:cap<=6?33:cap<=10?32:0,{}};
       if(lev.known){
          for(auto t:lifts)if(d%t.f==0&&t.c<=cap&&t.cost<=lev.known){
             if(d==gap&&Q0<=6&&!(t.opts>>(idx-1)&1))continue;
             for(int i=0;i<t.k;i++)t.s[i]*=d/t.f;
             lev.need.push_back(t);
          }
          sort(lev.need.begin(),lev.need.end(),[](auto&a,auto&b){return a.m<b.m;});
       }
       algo[Q].push_back(move(lev));
    }
 }
}
struct Witness{
    int d,known;
    int nonzero=0;
    vector<NeedMask> need;
};
constexpr uint64_t high=0x8080808080808080ULL;
uint64_t encode_count(int i,int n){
   assert(0<=n&&n<64);
   return uint64_t(n)<<(7*i);
}
constexpr uint64_t top9=(uint64_t(1)<<6)*0x0102040810204081ULL;
bool contains_count(uint64_t a,uint64_t b){return ((a|top9)-b&top9)==top9;}
int thresholds[2000];
struct InventoryScreen{
   Witness watch[36];
   int size;
   bool make(int Q,int *s,int r){
     size=0;
     for(auto&l:algo[Q]){
        Witness&w=watch[size++]; w.d=l.d;w.known=l.known;w.nonzero=0;w.need.clear();
        for(int j=0;j<r;j++)if(s[j]%l.d)w.nonzero|=1<<j;
        if(!w.nonzero)return false;
        if(!w.known)continue;
        for(auto&v:l.need){
            int j=0;uint64_t code=0;bool ok=true;
            for(int i=0;i<v.k;i++){
               while(j<r&&s[j]>v.s[i])j++;
               if(j==r||s[j]!=v.s[i]){ok=false;break;}
               code|=encode_count(j,v.n[i]);
            }
            if(ok)w.need.push_back({code,v.cost});
        }
        if(w.known>=37&&w.need.empty())return false;
     }
     return true;
   }
   bool passes(int q,int r,const Z*s,const int*n){
       uint64_t code=0;for(int i=1;i<=r;i++)code|=encode_count(i-1,n[i]);
       for(int a=0;a<size;a++){
          auto&w=watch[a];
          int T=0,rep=0;
          for(int t=w.nonzero;t;t&=t-1){
             int i=1+__builtin_ctz(t);T+=n[i];rep=max(rep,n[i]);
          }
          int d=w.d;
          if(T<8||T>37|| (T<=12&&d!=2) || (T==8&&rep!=8))return false;
          if(T<=w.known){
             bool b=false;
             for(auto u:w.need)if(u.minT<=T&&contains_count(code,u.mask)){b=true;break;}
             if(!b)return false;
          }else {
             bool ok=false;
             if(d%2==0)for(int i=1;i<=r;i++)if(n[i]>=4&&s[i]%d==d/2)ok=true;
             if(!ok)for(int f=2;f<=min(d,55)&&!ok;f++)if(d%f==0){
                int sum=0;for(int j=1;j<=r;j++)if(s[j]%d&&s[j]%(d/f)==0)sum+=n[j];
                int later=T-sum;
                if(d>f&&(later<8||(later<=12&&d/f!=2)))continue;
                for(int m=6;m<=10;m++)if(counts[m][f]&&counts[m][f]<=T&&sum>=m){ok=true;break;}
             }
             if(!ok)return false;
          }
       }
       return true;
   }
};

int boundD[2000];
void buildDen(){
    // Downward closure including divisors. Every actually attained
    // factor F at budget t has boundD[F] <= t.
    fill_n(boundD,2000,1000);boundD[1]=0;
    for(int t=8;t<=37;t++)
      for(int m=4;m<=10;m++)for(int f=2;f<60;f++)if(counts[m][f]&&counts[m][f]<=t)
        for(int u=1;f*u<2000;u++)if(boundD[u]<=t-m){
           if(t<15&&f*u>2)continue;
           if(t==15&&f*u!=2)continue;
           boundD[u*f]=min(boundD[u*f],t);
        }
    for(int i=2;i<2000;i++)for(int j=2*i;j<2000;j+=i)
       boundD[i]=min(boundD[i],boundD[j]);
}
bool extendable(const Sizes&s,const Sizes&n,const Anchor&A){
    const int q=s[0],step=q/A.base[0];
    if(step==1)return true;
    int used=A.lower;
    int b=1;
    for(int i=1;i<s.size();i++){
       if(b<A.base.size()&&A.base[b]*step==s[i])++b;
       else used+=n[i];
    }
    int rem=K-used;
    if(rem<target+1-(int)s.size()||rem<needLater[q])return false;
    for(int d=2;d<=step;d++)if(step%d==0){
        int t=rem,c=0;
        for(int i=1;i<s.size();i++)if(s[i]%d){t+=n[i];++c;}
        if(t<boundD[d] || (t<16&&c>1))return false;
        if(t<16){
           if(d!=2||!finalok[q])return false;
           for(int j=1;j<s.size();j++)if(s[j]%2){
              if(n[j]>8||binary_search(s.begin()+1,s.end(),2*s[j],greater<Z>()))return false;
           }
        }
    }
    return true;
}
// Necessary matching of the two projected families of active rows.
struct PairCheck { bool allow[1<<11]; } pairCheck;
struct Need{
   int q,T;
   bool operator<(const Need&b)const{return make_pair(q,T)<make_pair(b.q,b.T);}
};
map<int,pair<int,vector<Choice>>> cache;
struct Choose{
   Anchor& anchor;
   Sizes old,lb;
   int q,step,T,cap,extra,basecnt;
   int a[M+1]{},p[M+1]{};
   vector<int> width,area;
   bool ok=false;
   States& answers;
   int tested[12]{},good[12]{};
   Choose(Anchor&A,const Sizes&s,const Sizes&n,States& out):anchor(A),old(s),lb(n),q(old[0]),step(q/A.base[0]),extra(target-(old.size()-1)),answers(out){
       assert(step*A.base[0]==q);
       basecnt=anchor.lower;
       int b=1;
       for(int j=1;j<old.size();j++){
          if(b<A.base.size()&&old[j]==step*A.base[b])b++;
          else basecnt+=lb[j];
       }
       assert(b==A.base.size());
       T=K-basecnt;
       if(!extra || T<extra)return;
       width.assign(q+1,0);area.assign(q*q+1,100);area[0]=0;
       for(int i=1;i<A.base.size();i++)width[q-A.base[i]*step]=1;
       for(int i=1;i<old.size();i++){
         int x=old[i];
         for(int w=q-x;w>0;w--)if(width[w+x])width[w]=1;
         int u=x*x;
         for(int w=u;w<=q*q;w++)area[w]=min(area[w],area[w-u]+1);
       }
       cap=q;
       while(cap>0 && !width[cap])cap--;
       ok=cap>0;
   }
   bool integral(int t){
     return t+old[1]<=q && 2*t+0<=2*q && !binary_search(old.begin()+1,old.end(),(Z)t,greater<Z>());
   }
   long long states=0;
   void output(int f,int m,int d,int cost,int used,int u){
      if(q*f>=2000 || !(extra==d?finalok[q*f]:extendok[q*f]))return;
      if(d==0)return;
      if(T-m<needLater[q*f])return;
      if(d>extra||basecnt+m+extra-d>K||area[q*q-used]>K-m)return;
      ++tested[d];
      Sizes z{q*f},n{0};
      for(int j=1;j<old.size();j++){z.push_back(old[j]*f);n.push_back(lb[j]);}
      for(int i=0;i<m;i++){
        auto it=lower_bound(z.begin()+1,z.end(),(Z)a[i],greater<Z>());
        int j=it-z.begin();
        if(j<z.size()&&*it==a[i])n[j]++;
        else{z.insert(it,a[i]);n.insert(n.begin()+j,1);}
      }
      assert(z.size()==old.size()+d);
      if(z[1]+z[2]>z[0]||!anchor.fits(z,n))return;
      if(z.size()==target+1&&(z[1]*4<=z[0]||z[2]*9<=z[0]))return;
      // Basic per-new-tile row check in the complete plane.
      bool seen[M+1]{};
      int lim=1<<m;
      int sums[1<<M];sums[0]=0;
      for(int v=1;v<lim;v++){
        pairCheck.allow[v]=false;
        int b=__builtin_ctz(v);
        int l=sums[v]=sums[v&(v-1)]+a[b];
        if(l%f||l>cap*f||!width[l/f])continue;
        int h=__builtin_popcount(v);
        if(h>6||sc[m][h]>T||h*h*u*f>T*l||Z(cost)*l>10000LL*T*f)continue;
        pairCheck.allow[v]=true;
        for(int w=v;w;w&=w-1)seen[__builtin_ctz(w)]=true;
      }
      for(int i=0;i<m;i++)if(!seen[i])return;
      if(m>1)for(int b=1;b<lim;b*=2)if(!pairCheck.allow[b]){
          bool ok=false;
          for(int j=b+1;j<lim&&!ok;j++)if((j&b)&&pairCheck.allow[j]){
             for(int h=(lim-1)^j;h;h=(h-1)&(lim-1-j))if(pairCheck.allow[h|b]){ok=true;break;}
          }
          if(!ok)return;
      }
      if(z.size()<target+1&& !extendable(z,n,anchor))return;
      if(z.size()<=7&&!PlaneCheck().run(z,n,anchor,old))return;
      if(T<16&&f>1){
          for(int i=1;i<z.size();i++)if(z[i]%f)n[i]=8;
          if(!anchor.fits(z,n))return;
      }
      if(z[0]%2==0&&z.size()<target+1){
          int odd=0,cnt=0,ent=0;
          // All initial sizes are even unless step*f is odd.
          if(step*f%2==0){
             int used=anchor.lower;
             for(int j=1;j<z.size();j++){
                if(z[j]%2){odd++;ent=j;cnt+=n[j];}
                if(find(anchor.base.begin()+1,anchor.base.end(),z[j]/(step*f))==anchor.base.end()||z[j]%(step*f))used+=n[j];
             }
             if(odd==1&&cnt+K-used<16){
                 n[ent]=8;
                 if(!anchor.fits(z,n))return;
             }
          }
      }
      ++good[d];
      join(answers,z,n);
   }
   void pad(int f,int m,int d,int last,int cost,int used,int c){
       if(c>cap||Z(cost)*c>10000LL*T)return;
       if(m>10||m*m*m>T*T||m+extra-d>T||q*f>=2000||T-m<needLater[q*f])return;
       output(f,m,d,cost,used,c);
       if(m>=10||(m+1)*(m+1)*(m+1)>T*T)return;
       if(d==extra&&(m==0||a[m-1]%f))return;
       for(int h=last;h>0;--h){
          if(d==extra&&h*f!=a[m-1])break;
          if(!integral(h))continue;
          int e=d+(m==0||a[m-1]!=h*f);
          if(e>extra)continue;
          int nz=used+h*h;
          if(nz>q*q-anchor.cross*step*step)continue;
          int ne=cost+10000/h;
          int nc=c;while(nc*nc<nz)nc++;
          if(nc>cap||Z(ne)*nc>10000LL*T)continue;
          a[m]=h*f;
          pad(f,m+1,e,h,ne,nz,nc);
       }
   }
   void run(){
     if(!ok)return;
     pad(1,0,0,cap,0,0,1);
     if(T<8||(T<16&&T<7+extra))return;
     bool any=false;for(int f=2;f*q<2000&&f<=55;f++)if(extendok[f*q]&&boundD[f]<=T)any=true;
     if(!any)return;
     for(int c=1;c<=cap;c++){
       auto&ent=cache[c+1000*extra];
       if(ent.first<T){
         Gen g;g.run(T,c,extra);ent.second=move(g.possibilities);ent.first=T;
       }
       for(const auto&w:ent.second){
          if(w.f*q>=2000||!extendok[w.f*q]||boundD[w.f]>T||T-w.m<needLater[w.f*q])continue;
          if(w.score>T*10000||w.m*w.m*w.m>T*T)continue;
          if(w.a[0]+old[1]*w.f>q*w.f)continue;
          int d=0,used=0,cost=0;
          for(int j=0;j<w.m;j++){
             a[j]=w.a[j];if(j==0||a[j]!=a[j-1])d++;
             used+=a[j]*a[j];cost+=10000*w.f/a[j];
          }
          if(d>extra)continue;
          assert(used%(w.f*w.f)==0);
          used/=w.f*w.f;
          if(used>q*q-anchor.cross*step*step)continue;
          pad(w.f,w.m,d,cap,cost,used,c);
       }
     }
   }
};
using Profile=array<uint16_t,19>;
set<Profile> profiles;
long long examined=0,visited=0,trials=0,positive=0;
int origin=0;
struct Volume{
   InventoryScreen screen;bool screenDone,screenGood;
   Z q,u[12]{},s[12]{},v[12]{},d[12]{},g[12]{},mn[12]{},need[12]{};
   int park[12]{},n[12]{},r;
   void recurse(int i,int left,int num,Z V){
      if(V<0||V>left*v[i]||num>park[i])return;
      if(i==r-1){
        Z f=V/v[i];
        if(f*v[i]!=V||num+f>park[i])return;
        n[i]=mn[i]+f;n[r]=mn[r]+left-f;
        Z area=0;
        for(int j=1;j<=r;j++)area+=n[j]*s[j]*s[j];
        if(area<2*q*q)return;
        Z sum=0;int tot=0;
        for(int j=1;j<=r;j++){sum+=n[j]*cube(s[j]);tot+=n[j];}
        assert(sum==cube(q)&&tot==K);
        positive++;
        for(int h=2;h<=12;h++)if(q%h==0){
          int stock=0;for(int j=1;j<=r;j++)if(s[j]%h)stock+=n[j];
          if(stock<8)return;
        }
        if(!screenDone){int temp[10]{};for(int i=1;i<=r;i++)temp[i-1]=s[i];screenGood=screen.make(q,temp,r);screenDone=true;}
        if(!screenGood){supportMiss++;return;}
        if(!screen.passes(q,r,s,n)){divMiss++;return;}
        Profile p{};
        p[0]=q;
        for(int j=1;j<=r;j++){p[2*j-1]=s[j];p[2*j]=n[j];}
        moment::q=q;moment::r=r;
        for(int i=1;i<=r;i++){moment::s[i-1]=s[i];moment::n[i-1]=n[i];}
        if(moment::test()==0){
           if(q%2==0){
             int rep=0;Z y=0;
             for(int j=1;j<=r;j++)if(s[j]%2)rep+=n[j],y=s[j];
             if(rep<16){
                if(rep!=8)return;
                for(int j=1;j<=r;j++)if(s[j]==2*y)return;
             }
           }
           profiles.insert(p);
        }
        return;
      }
      if(!left&&V)return;
      Z avail=V-left*v[i+1];
      int lo=avail<=0?0:1+(avail-1)/(v[i]-v[i+1]);
      int hi=min(left,park[i]-num);
      Z alt=V-lo*v[i];
      for(int k=lo;k<=hi&&alt>=0;k++,alt-=v[i]){
          if(g[i+1]>1&&alt%g[i+1])continue;
          n[i]=mn[i]+k;
          recurse(i+1,left-k,num+k,alt);
      }
   }
   void solve(const Sizes&S,const Sizes&counts,const Anchor&A){
     if(S[0]>=2000||!finalok[S[0]])return;
     screenDone=false;examined++;
     r=S.size()-1;q=S[0];assert(q<=10000&&r==target);
     if(S[1]*4<=q||S[2]*9<=q)return;
     int b=1,mul=q/A.base[0];
     g[r]=0;
     for(int i=r;i>=1;i--){
        s[i]=S[i];u[i]=cube(S[i]);
        v[i]=u[i]-u[r];
        if(i<r)g[i]=gcd(v[i],g[i+1]);
     }
     if(g[1]>1&&(cube(q)-K*u[r])%g[1])return;
     for(auto&req:A.list){
       b=1;int left=K;Z rest=cube(q)-K*u[r];
       bool skip=false;
       for(int i=1;i<=r;i++){
         mn[i]=(b<A.base.size()&&A.base[b]*mul==S[i])?req[b++]:counts[i];
         left-=mn[i];rest-=mn[i]*v[i];
         int mx=min<Z>(K,cube(q/S[i]));
         if(K==47&&r>=8){
           if(q==2*S[i])mx=min(mx,halves);
           if(i==1&&q==3*S[i])mx=min(mx,24);
         }
         park[i]=mx-(K-left);
         if(park[i]<0||rest<0||left<0){skip=true;break;}
       }
       if(skip)continue;
       trials++;
       recurse(1,left,0,rest);
     }
   }
};
void finishOne(const Sizes &s,const Sizes &n,const Anchor&A,Volume&v){
  int q=s[0],b=1,t=K-A.lower,g=q/A.base[0];
  for(int i=1;i<s.size();i++){
    if(b<A.base.size()&&s[i]==g*A.base[b])b++;
    else t-=n[i];
  }
  if(t<=0||!extendable(s,n,A))return;
  vector<unsigned char> width(q+1);
  for(int j=1;j<A.base.size();j++)width[q-g*A.base[j]]=1;
  for(int j=1;j<s.size();j++){
    int d=s[j];for(int p=q-d;p>0;p--)width[p]|=width[p+d];
  }
  Sizes u(s.size()+1),m(n.size()+1);
  for(int f=1;f<=3&&f*f*f<=t;f++){
    if(f*q>=2000||!finalok[f*q])continue;
    int j=s.size();
    u[0]=f*q;
    for(int i=1;i<s.size();i++){u[i]=f*s[i];m[i]=n[i];}
    for(int p=1;p<q&&p+f*s[1]<=f*q;p++){
       if(gcd(f,p)!=1)continue;
       if(f==2&&t<16&&binary_search(s.begin()+1,s.end(),(Z)p,greater<Z>()))continue;
       if(!width[p] && !(f==1&&((2*p<q&&width[2*p])||(3*p<q&&width[3*p]))))continue;
       while(j>1&&f*s[j-1]<p){u[j]=f*s[j-1];m[j]=n[j-1];j--;}
       if(j>1&&f*s[j-1]==p)continue;
       m[j]=f*f*f;u[j]=p;
       v.solve(u,m,A);
    }
  }
}

int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    init();warm();
    auto data=loadAnchors();
    assert(argc>=3);K=atoi(argv[1]);target=atoi(argv[2]);
    assert(K>=28&&K<=47 && target>=2 && target<=9);
    int index=0;
    for(auto&[base,A]:data){
        ++index;
        if(K==47&&base.size()==2)continue;
        if(argc>3 && index<atoi(argv[3]))continue;
        if(argc>4 && index>atoi(argv[4]))continue;
        int offset=base.size()-1;if(offset>target||A.lower+target-offset>K)continue;
        assert(argc>=5&&atoi(argv[3])==atoi(argv[4])&&K==47&&target==9);
        assert(argc==7&&(index==8||index==4));mode=atoi(argv[6]);
        halves=atoi(argv[5]);assert(halves>=3&&halves<=6);
        auto vv=A.list;A.list.clear();A.lower=47;
        for(auto z:vv)if(z[1]<=halves){
            z[1]=halves;A.append(z,A.cross);
        }
        assert(!A.list.empty());
        // Retain a representative dominating every lower vector, if available.
        Sizes low=A.list[0];
        for(auto& z:A.list)for(int j=1;j<z.size();j++)low[j]=min(low[j],z[j]);
        A.list={low};A.lower=accumulate(low.begin()+1,low.end(),0);
        cerr<<"fixed "<<halves<<" quarter or third "<<low[2]<<"\n";
        readExtra(index,A);buildDen();
        ifstream G("final-scales.txt");assert(G);set<int> allQ;int g0,up;
        while(G>>g0>>up)if(up>=9)allQ.insert(g0);
        fill_n(extendok,2000,0);fill_n(needLater,2000,1000);
        assert(mode>=1&&mode<=4);
        for(int a=1;a<2000;a++)if(finalok[a]){
           int x=a/Q0,typ=(x%5==0?1:(x%2==1?2:(x%3?3:4)));
           int block=getenv("BLOCK")?atoi(getenv("BLOCK")):0;
           assert(block>=0&&block<=3);
           // In group four split by v2 of x, with the last class saturated.
           if(!allQ.count(a)||typ!=mode||(block&&min(__builtin_ctz((unsigned)x),3)!=block))finalok[a]=0;
           else for(int b=Q0;b<=a;b+=Q0)if(a%b==0){extendok[b]=1;needLater[b]=min(needLater[b],boundD[a/b]);}
        }
        pool.erase(remove_if(pool.begin(),pool.end(),[&](Rec x){
          if(!counts[x.m][x.f])return true;
          if(x.m<=8&&x.f>=6)return true;
          if(x.m==7&&x.f!=4)return true;
          for(int a=Q0*x.f;a<2000;a+=Q0*x.f)if(finalok[a])return false;
          return true;
        }),pool.end());
        cerr<<"anchor "<<index<<" count "<<A.lower<<"\n";
        vector<States> layers(target+1);
        Sizes initial(base.size(),1);initial[0]=0;
        layers[offset].emplace(base,initial);
        numSystems=numPos=numArea=0;
        Volume vol;
        auto flush=[&](){ for(auto&[s,n]:layers[8])finishOne(s,n,A,vol);layers[8].clear(); };
        for(int i=offset;i<=target;i++){
            int top=layers[i].empty()?0:layers[i].rbegin()->first[0];
            cerr<<"layer "<<i<<" "<<layers[i].size()<<"/"<<top<<" t="<<double(clock())/CLOCKS_PER_SEC<<" tested "<<examined<<" profiles "<<profiles.size()<<"\n";
            int done=0;
            for(auto&[s,n]:layers[i]){
                if(i==target){vol.solve(s,n,A);continue;}
                int rem=target-i;
                auto add=[&](States& nxt){
                   for(auto&[z,lower]:nxt){
                       if(z.size()==target+1)vol.solve(z,lower,A);
                       else join(layers[z.size()-1],z,lower);
                   }
                };
                if(rem>=2){
                    States nxt;
                    Choose x(A,s,n,nxt);x.run();
                    add(nxt);
                }else{
                    finishOne(s,n,A,vol);
                }
                if(i<8&&layers[8].size()>320000)flush();
                if(++done%(i<=5?20:(i<=7?500:10000))==0)cerr<<"progress "<<done<<" q "<<s[0]<<" t="<<double(clock())/CLOCKS_PER_SEC<<" tested "<<examined<<" profiles "<<profiles.size()<<" next "<<layers[i+1].size()<<"\n";
            }
            layers[i].clear();
        }
        cerr<<"support discarded "<<supportMiss<<" divisor discarded "<<divMiss<<"\n";
        cerr<<"end "<<index<<" checked "<<examined<<" positive "<<positive<<" trials "<<trials<<" unique "<<profiles.size()<<" t="<<double(clock())/CLOCKS_PER_SEC<<"\n";
    }
    for(auto& v:profiles)cout.write((char*)v.data(),(2*target+1)*2);
    return 0;
}
