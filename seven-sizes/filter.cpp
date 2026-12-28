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
constexpr int R=9;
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
int main(int argc,char **argv){
    ofstream trail;
    if(argc>1){trail.open(argv[1]);assert(trail.good());}
    string line;
    map<pair<int,int>,int> counts;
    ifstream f("tri.txt");assert(f.good());
    map<int,vector<vector<pair<int,int>>>> seed;
    while(getline(f,line)){
        istringstream z(line);int q,area,a,b;z>>q>>area;
        vector<pair<int,int>> v;
        while(z>>a>>b)v.push_back({a,b});
        seed[q].push_back(v);
    }
    while(getline(cin,line)){
        istringstream z(line);
        Test t{};z>>t.q;
        int a,b;
        assert(1<t.q && t.q<=2500);
        int64_t volume=0;
        while(z>>a){
            assert(z>>b);
            assert(t.r<R && b>0 && b<=47 && a>0 && a<t.q && (!t.r || a<t.s[t.r-1]));
            volume+=int64_t(a)*a*a*b;
            t.s[t.r]=a;t.n[t.r++]=b;
        }
        assert(t.r && volume==int64_t(t.q)*t.q*t.q);
#ifdef SMALL
        static int qq=-1;
        if(t.q!=qq){qq=t.q;cerr<<"board "<<qq<<"\n";}
#endif
        set<int> anchors;
        for(auto&[q,requirements]:seed)if(t.q%q==0){
            for(auto&lower:requirements){
                int mask=0;
                for(auto [s,count]:lower){
                    int j=0;
                    while(j<t.r&&t.s[j]!=s*(t.q/q))j++;
                    if(j==t.r||t.n[j]<count){mask=0;break;}
                    mask|=1<<j;
                }
                if(mask)anchors.insert(mask);
            }
        }
        assert(!anchors.empty());
        if(t.q==2*t.s[0]&&t.n[0]==7)anchors={1};
        int c=0;
        for(int mask:anchors){
            Test x=t;x.mask=mask;
            c=max(c,x.classify());
        }
        counts[{t.r,c}]++;
        if(argc>1 && c>=2)trail<<line<<"\n";
        if(c==3)cout<<line<<endl;
    }
    for(auto& [key,v]:counts)cerr<<key.first<<" level "<<key.second<<" "<<v<<"\n";
}
