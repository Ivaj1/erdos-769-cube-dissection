// Independent implementation for the 47-piece question. Ivaj with OpenAI Codex.
// See README for the coverage and the relation to the other computation.
#include <algorithm>
#include <array>
#include <cassert>
#include <tuple>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <vector>
#ifdef NDEBUG
#error Assertions must be enabled
#endif
using namespace std;
using Z = long long;
using V = vector<int>;
using A = array<Z,5>;
using Key = pair<int,V>;  // board, decreasing sides
struct Equation {A row; Z right, count;};
Z cube(Z x){return x*x*x;}
Z square(Z x){return x*x;}
int budget(int T){int m=0;while(cube(m+1)<=square(T))++m;return m;}

set<Key> catalog[6];
Z visited[6][6]={},solved[6][6]={};

// An independent section tiler, trying squares in ascending order.
// Failure to finish is never a reason for rejection.
bool section(int Q, const V& sorted, V n){
    V top(Q);
    int effort=0;
    function<bool()> go=[&](){
        if(++effort>1500) return true;
        int x=min_element(top.begin(),top.end())-top.begin();
        int y=top[x];
        if(y==Q)return true;
        int len=0;
        while(x+len<Q && top[x+len]==y)++len;
        for(int i=int(n.size())-1;i>=0;i--){
            int s=sorted[i];
            if(!n[i] || s>len || y+s>Q)continue;
            fill_n(top.begin()+x,s,y+s);--n[i];
            if(go())return true;
            fill_n(top.begin()+x,s,y);++n[i];
        }
        return false;
    };
    return go();
}

struct Search{
    int q,j,e,T,M;
    V old,coins;
    vector<Equation> rows;
    vector<vector<int>> edges;
    array<int,5> choice{};
    set<Key> tried;

    // Enumerate the fresh counts. Once these are fixed, old areas are
    // drawn on the old grid. Integral area coins solve the relaxed case.
    bool screen(int Q,const V& fresh,const V& merged){
        int f=Q/q;
        bool skip=j+e==5 && j>0;
        V n(j+e);
        auto oldArea=[&](auto&& self,int a,int area,int left)->bool{
            if(area==0) return section(Q,merged,n);
            if(a==j || left==0 || coins[area]>left)return false;
            int s=old[a],idx=find(merged.begin(),merged.end(),f*s)-merged.begin();
            for(int i=0;i<=min({left,area/(s*s),(q/s)*(q/s)});i++){
                n[idx]=i;
                if(self(self,a+1,area-i*s*s,left-i))return true;
            }
            n[idx]=0;
            return false;
        };
        auto fill=[&](auto&& self,int a,int area,int used,Z w)->bool{
            if((__int128)area*w*w>(__int128)square(T*1000LL)*Q*Q)return false;
            if(a==e){
                int rem=Q*Q-area;
                if(rem%(f*f))return false;
                rem/=f*f;
                return coins[rem]<=47-used &&
                    (skip || oldArea(oldArea,0,rem,47-used));
            }
            int s=fresh[a],idx=find(merged.begin(),merged.end(),s)-merged.begin();
            int lim=min({M-used-(e-a-1),(Q*Q-area)/(s*s),(Q/s)*(Q/s)});
            // At least one of each remaining fresh length.
            for(int i=1;i<=lim;i++){
                n[idx]=i;
                if(self(self,a+1,area+i*s*s,used+i,w+Z(i)*(1000*Q/s)))return true;
            }
            return false;
        };
        return fill(fill,0,0,0,0);
    }

    void evaluate(const A& lower){
        visited[j][e]++;
        // Leading pivots on the ordinary side variables, fraction-free
        // Bareiss updates, followed by common-denominator substitution.
        Z m[5][6]{},prev=1,w=0;
        for(int i=0;i<e;i++){
            const auto& r=rows[choice[i]];
            for(int k=0;k<e;k++)m[i][k]=r.row[k];
            m[i][e]=r.right; w=max(w,r.right);
        }
        for(int a=0;a<e-1;a++){
            int b=a;while(b<e && !m[b][a])++b;
            if(b==e)return;
            if(b!=a)swap(m[a],m[b]);
            for(int i=a+1;i<e;i++)for(int k=a+1;k<=e;k++){
                Z x=m[a][a]*m[i][k]-m[i][a]*m[a][k];
                assert(x%prev==0);
                m[i][k]=x/prev;
            }
            prev=m[a][a];
        }
        Z den=abs(m[e-1][e-1]);
        if(!den)return;
        A h{};
        Z g=den,last=0;
        for(int i=e-1;i>=0;i--){
            Z c=den*m[i][e];
            for(int k=i+1;k<e;k++)c-=m[i][k]*h[k];
            assert(c%m[i][i]==0);
            h[i]=c/m[i][i];
            if(h[i]<=last || h[i]>=q*den)return;
            last=h[i];g=gcd(g,h[i]);
        }
        Z f=den/g,Q=q*f;
        Z bound=3;for(int a=1;a<j+e;a++)bound*=6;
        assert(Q<=bound);
        V fresh,merged;
        for(int s:old)merged.push_back(s*f);
        Z area=0,cost=0;
        for(int i=0;i<e;i++){
            Z s=h[i]/g;
            if(find(merged.begin(),merged.end(),s)!=merged.end())return;
            fresh.push_back(s);
            merged.push_back(s);
            area+=lower[i]*s*s;
            cost+=1000*w*f*lower[i]/s;
        }
        if(cost>1000*T || area>Q*Q)return;
        sort(merged.begin(),merged.end(),greater<int>());
        if(j+e>=2 && merged[0]+merged[1]>Q)return;
        if(j+e==5 && (4*merged[0]<=Q || 9*merged[1]<=Q))return;
        Key item{int(Q),merged};
        if(!tried.insert(item).second || catalog[j+e].count(item))return;
        solved[j][e]++;
        if(screen(Q,fresh,merged))catalog[j+e].insert(item);
    }

    // An e-clique includes every pair that could be in an ordered
    // independent basis, via signs of partial sums of the two equations.
    void cliques(int depth,const A& lower,const V& ids){
        V tail;
        for(int k:ids){
            const auto& r=rows[k];
            if(!depth && r.count>3)break;
            A t=lower; int copies=0;
            for(int i=0;i<e;i++){
                t[i]=max(t[i],r.row[i]);
                copies+=t[i];
            }
            if(copies>M || cube(copies-r.count)>square(T-square(r.count)))continue;
            choice[depth]=k;
            if(depth+1==e){evaluate(t);continue;}
            if(depth==0){cliques(1,t,edges[k]);continue;}
            tail.clear();
            set_intersection(edges[k].begin(),edges[k].end(),ids.begin(),ids.end(),back_inserter(tail));
            if(int(tail.size())>=e-depth-1)cliques(depth+1,t,tail);
        }
    }

    void run(const Key& prefix,int width){
        q=prefix.first;old=prefix.second;j=old.size();e=width;T=47-j;M=budget(T);
        coins.assign(q*q+1,100);coins[0]=0;
        V subtract(q,100);subtract[0]=0;
        for(int s:old){
            for(int a=s;a<q;a++)subtract[a]=min(subtract[a],1+subtract[a-s]);
            for(int a=s*s;a<=q*q;a++)coins[a]=min(coins[a],1+coins[a-s*s]);
        }
        auto gen=[&](auto&& self,int i,int h,A a)->void{
            if(i==e){
                if(h)for(int b=1;b<=q;b++)
                    if(subtract[q-b]<=46 && (h!=1 || b!=q)) rows.push_back({a,b,h});
                return;
            }
            for(int c=0;c<=6-h;c++){a[i]=c;self(self,i+1,h+c,a);}
        };
        gen(gen,0,0,{});
        sort(rows.begin(),rows.end(),[](const auto& a,const auto& b){
            return tie(a.count,a.right,a.row)<tie(b.count,b.right,b.row);
        });
        edges.resize(rows.size());V ids;
        for(int k=0;k<int(rows.size());k++){
            ids.push_back(k);
            if(e==1 || (e==2 && rows[k].count>3))continue;
            for(int l=k+1;l<int(rows.size());l++){
                Z c=0,lo=0,hi=0;
                for(int a=0;a<e;a++){
                    c+=rows[k].row[a]*rows[l].right-rows[l].row[a]*rows[k].right;
                    lo=min(lo,c);hi=max(hi,c);
                }
                if(lo<0 && hi>0)edges[k].push_back(l);
            }
        }
        cliques(0,{1,1,1,1,1},ids);
    }
};

int main(){
    catalog[0].insert({1,{}});
    ofstream out("all.txt");
    for(int k=1;k<=5;k++){
        for(int j=0;j<k;j++){
            for(const auto& prefix:catalog[j])Search().run(prefix,k-j);
            cerr<<"old "<<j<<" fresh "<<k-j<<" cliques "<<visited[j][k-j]
                <<" screens "<<solved[j][k-j]<<" cumulative "<<catalog[k].size()<<endl;
        }
        ofstream listing("states"+to_string(k)+".txt");
        int found=0;
        for(auto& item:catalog[k]){
            const int Q=item.first; const V& s=item.second;
            listing<<Q;
            for(int t:s)listing<<' '<<t;
            listing<<'\n';
            if(k==1 || Q>=4*s[0] || Q>=9*s[1])continue;
            V counts(k);
            auto count=[&](auto&& self,int a,int left,Z vol,Z area)->void{
                if(vol<left*cube(s.back()) || vol>left*cube(s[a]))return;
                int cap=min<Z>(left-(k-a-1),cube(Q/s[a])-(47-left));
                if(a+1==k){
                    if(left>cap || vol!=left*cube(s[a]) || area+left*square(s[a])<2*square(Q))return;
                    counts[a]=left;
                    out<<Q;
                    for(int i=0;i<k;i++)out<<' '<<s[i]<<' '<<counts[i];
                    out<<'\n';found++;return;
                }
                for(int n=1;n<=cap;n++){
                    counts[a]=n;
                    self(self,a+1,left-n,vol-n*cube(s[a]),area+n*square(s[a]));
                }
            };
            count(count,0,47,cube(Q),0);
        }
        cout<<"sizes "<<k<<" states "<<catalog[k].size()<<" maximum grid "<<catalog[k].rbegin()->first
            <<" profiles "<<found<<endl;
    }
}
