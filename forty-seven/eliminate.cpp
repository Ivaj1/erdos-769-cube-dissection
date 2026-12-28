// Exact filters for integer-box cube inventories, using line and layer counts.
#include <algorithm>
#include <array>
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
    bool residue(const Row& m,Rows& list){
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
                le|=z*q<=target;ge|=z*q>=target;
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
        return cached[v]=residue(v,w)&&place(v,w,5000);
    }
#ifdef SMALL
    // For small boards also try to tile the square directly.
    // Keyed by nonzero (side,count) entries, independent of global labels.
    bool planar_small(const Row& v){
        static map<vector<int>,bool> memo;
        vector<int> key{q};
        vector<pair<int,int>> items;
        for(int i=0;i<r;i++)if(v[i]){
            key.push_back(s[i]);key.push_back(v[i]);items.emplace_back(s[i],v[i]);
        }
        auto it=memo.find(key);
        if(it!=memo.end())return it->second;
        if(!planar(v))return memo[key]=false;
        vector<int> skyline(q);
        int budget=2000;
        auto fillSquare=[&](auto&& self,int count)->bool{
            if(!count || --budget<0)return true;
            auto origin=min_element(skyline.begin(),skyline.end());
            auto last=origin;
            while(last!=skyline.end() && *last==*origin)++last;
            int y=*origin;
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
        return memo[key]=fillSquare(fillSquare,num);
    }
#endif
    int classify(){
        auto planes=choices(2,n);
        if(!residue(n,planes))return 0;
        lines=choices(1,n);
        Rows rest;
#ifdef SMALL
        for(auto& v:planes)if(planar_small(v))rest.push_back(v);
#else
        for(auto& v:planes)if(planar(v))rest.push_back(v);
#endif
        if(!residue(n,rest))return 1;
        if(!place(n,rest,50000))return 2;
        return 3;
    }
};
int main(int argc,char **argv){
    ofstream trail;
    if(argc>1){trail.open(argv[1]);assert(trail.good());}
    string line;
    map<pair<int,int>,int> counts;
    while(getline(cin,line)){
        istringstream z(line);
        Test t{};z>>t.q;
        int a,b;
        assert(1<t.q && t.q<=300);
        int64_t volume=0;
        while(z>>a){
            assert(z>>b);
            assert(t.r<R && b>0 && b<=47 && a>0 && a<t.q && (!t.r || a<t.s[t.r-1]));
            volume+=a*a*a*b;
            t.s[t.r]=a;t.n[t.r++]=b;
        }
        assert(t.r && volume==t.q*t.q*t.q);
#ifdef SMALL
        static int qq=-1;
        if(t.q!=qq){qq=t.q;cerr<<"board "<<qq<<"\n";}
#endif
        int c=t.classify();
        counts[{t.r,c}]++;
        if(argc>1 && c>=2)trail<<line<<"\n";
        if(c==3)cout<<line<<endl;
    }
    for(auto& [key,v]:counts)cerr<<key.first<<" level "<<key.second<<" "<<v<<"\n";
}
