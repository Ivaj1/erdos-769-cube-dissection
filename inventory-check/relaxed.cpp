// Ivaj, assisted by OpenAI Codex. Optional relaxed r<=5 check.
// Input rows: q, minimum cross area, then pairs (side,count).
// The cross area is ignored. Supply your own rows for an independent comparison.
// This is an optional implementation of BLIND.md, written after reading the
// earlier solvers. Do not consult it before freezing a blind implementation.
#include <algorithm>
#include <array>
#include <cassert>
#include <functional>
#include <iostream>
#include <iterator>
#include <map>
#include <numeric>
#include <set>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
#ifdef NDEBUG
#error assertions required
#endif
using I=long long;
using List=vector<I>;
using EQ=array<I,5>;
using Bag=map<I,I,greater<I>>;
I cube(I x){return x*x*x;}
map<List,vector<Bag>> table;
set<List> profiles;
long long total[6]{};
struct Trial{
 List base;
 vector<Bag> seeds;
 int reserved=47;
 set<List> done;
 bool within(const List&s,const List&n){
    I space=cube(s[0]),pieces=0;
    for(size_t j=1;j<s.size();++j){
        space-=n[j]*cube(s[j]);
        pieces+=n[j];
        if(pieces>cube(s[0]/s[j]))return false;
    }
    return pieces<=47&&space>=0;
 }
 void final_counts(const List&s,List n,int j,I left,I volume){
    int k=s.size()-1;
    if(j==k-1){
       I delta=cube(s[j])-cube(s[k]),excess=volume-left*cube(s[k]);
       if(excess%delta)return;
       I x=excess/delta;
       if(x<n[j]||left-x<n[k])return;
       n[j]=x;n[k]=left-x;
       if(!within(s,n))return;
       List row{s[0]};I area=0;
       for(int h=1;h<=k;h++){
          row.push_back(s[h]);row.push_back(n[h]);area+=n[h]*s[h]*s[h];
       }
       if(area>=2*s[0]*s[0])profiles.insert(row);
       return;
    }
    for(;n[j]<=left&&n[j]*cube(s[j])<=volume;n[j]++){
       if(47-left+n[j]>cube(s[0]/s[j]))break;
       if(volume-n[j]*cube(s[j])>(left-n[j])*cube(s[j+1]))continue;
       final_counts(s,n,j+1,left-n[j],volume-n[j]*cube(s[j]));
    }
 }
 // In old units the fresh area is integral. Drop the old-square
 // coin test, cross area, projections and all row/count couplings.
 // w is a lower bound on 1000 W. v is area in the enlarged grid.
 static bool area(List x,I q,I f,int T){
    int M=1;while(cube(M+1)<=T*T)M++;
    auto search=[&](auto&& self,int i,int used,I v,I w)->bool{
        if(i==int(x.size())){
            if(v%(f*f))return false;
            I N=q*f;
            return (__int128)v*w*w<=(__int128)N*N*T*T*1000*1000;
        }
        for(int j=1;used+j<=M;j++){
            v+=x[i]*x[i];if(v>=q*q*f*f)break;
            w+=1000*q*f/x[i];
            if(self(self,i+1,used+j,v,w))return true;
        }
        return false;
    };
    return search(search,0,0,0,0);
 }
 void extend(const List&s,int T,int e){
    int q=s[0];assert(q<100000&&q%base[0]==0);
    // Allowed old sums include at least one original support label.
    // Repetitions are unbounded. Only positive residual widths are used.
    vector<bool> ok(q);
    for(size_t i=1;i<base.size();i++)ok[base[i]*(q/base[0])]=true;
    for(int d=1;d<q;d++)if(ok[d])for(size_t i=1;i<s.size();i++)if(d+s[i]<q)ok[d+s[i]]=true;
    // Generate such equations by sorted multisets of column indices.
    vector<EQ> pool;
    for(int h=1;h*h<=T;h++){
        EQ a{};
        auto gen=[&](auto&& self,int count,int min_col)->void{
            if(count==0){
                for(int b=1;b<q;b++)if(ok[q-b]){a[e]=b;pool.push_back(a);}
                return;
            }
            for(int j=min_col;j<e;j++){a[j]++;self(self,count-1,j);a[j]--;}
        };gen(gen,h,0);
    }
    // Positive ordered lengths require both signs in differences of
    // normalized partial sums of distinct independent rows.
    vector<vector<int>> adj(pool.size());
    for(int j=0;j<int(pool.size());j++)for(int i=0;i<j;i++){
        I c=0;bool lower=false,upper=false;
        for(int x=0;x<e;x++){
            c+=pool[i][x]*pool[j][e]-pool[j][x]*pool[i][e];
            lower|=c<0;upper|=c>0;
        }
        if(lower&&upper)adj[i].push_back(j);
    }
    vector<int> which;
    set<List> tried;
    auto check=[&](){
        // Integer row elimination with a pivot for each unknown.
        EQ m[4];for(int j=0;j<e;j++)m[j]=pool[which[j]];
        for(int j=0;j<e;j++){
            int i=j;while(i<e&&!m[i][j])++i;
            if(i==e)return;
            swap(m[i],m[j]);
            for(int k=0;k<e;k++)if(k!=j&&m[k][j]){
               I a=m[j][j],b=m[k][j],g=0;
               for(int h=0;h<=e;h++){m[k][h]=a*m[k][h]-b*m[j][h];g=gcd(g,m[k][h]);}
               if(g)for(int h=0;h<=e;h++)m[k][h]/=g;
            }
        }
        // The lcm of the reduced denominators of q times the new sides.
        I f=1;
        for(int i=0;i<e;i++){
           if(m[i][i]<0){m[i][i]*=-1;m[i][e]*=-1;}
           if(m[i][e]<=0||m[i][e]>=q*m[i][i])return;
           f=lcm(f,m[i][i]/gcd(m[i][e],m[i][i]));
        }
        assert(f<=648&&q*f<=7776);
        List x;
        for(int i=0;i<e;i++){
            I side=m[i][e]*f/m[i][i];
            if(i>0&&side>=x.back())return;
            for(size_t j=1;j<s.size();j++)if(side==s[j]*f)return;
            x.push_back(side);
        }
        List u=s;for(auto&z:u)z*=f;
        u.insert(u.end(),x.begin(),x.end());
        sort(u.begin()+1,u.end(),greater<I>());
        if(u[1]+u[2]>u[0]||done.count(u)||!tried.insert(u).second)return;
        if(!area(x,q,f,T))return;
        walk(u);
    };
    auto enumerate=[&](auto&& self,const vector<int>&cands)->void{
        for(auto j:cands){
            which.push_back(j);
            if(int(which.size())==e)check();
            else{
                vector<int> sub;
                set_intersection(cands.begin(),cands.end(),adj[j].begin(),adj[j].end(),back_inserter(sub));
                self(self,sub);
            }
            which.pop_back();
        }
    };
    for(int i=0;i<int(pool.size())&&accumulate(pool[i].begin(),pool[i].begin()+e,0)<=3;i++){
       which.clear();which.push_back(i);
       if(e==1)check();else enumerate(enumerate,adj[i]);
    }
 }
 void walk(const List&s){
    // All continuations depend only on the original support and this
    // primitive union. Completed-stock tests must not prune extensions.
    if(!done.insert(s).second)return;
    int r=s.size()-1;
    bool go=false;
    for(auto& b:seeds){
        List n(s.size(),1);
        for(int j=1;j<=r;j++){
            I a=s[j]*base[0];
            if(a%s[0]==0&&b.count(a/s[0]))n[j]=b.at(a/s[0]);
        }
        if(!within(s,n))continue;
        go=true;
        if(r>=2&&4*s[1]>s[0]&&9*s[2]>s[0])final_counts(s,n,1,47,cube(s[0]));
    }
    if(!go)return;
    total[r]++;
    for(int e=1;r+e<=5;e++)extend(s,47-reserved-(r-int(base.size())+1),e);
 }
 void run(){
    for(auto& b:seeds){int m=0;for(auto[x,n]:b)m+=n;reserved=min(reserved,m);}
    walk(base);
 }
};
int main(){
    string line;
    while(getline(cin,line)){
        istringstream is(line);
        I q,cross,x,n;
        assert(is>>q>>cross);
        assert(2<=q&&q<=12);
        Bag b; List base{q}; I g=q,m=0;
        while(is>>x){
            assert(is>>n);
            assert(0<x&&x<base.back()&&n>0&&n<=47);
            g=gcd(g,x);m+=n;b[x]=n;base.push_back(x);
        }
        assert(is.eof()&&g==1&&m<47&&base.size()>=2&&base.size()<=5);
        table[base].push_back(b);
    }
    assert(!table.empty());
    for(auto& [key,group]:table){
        Trial t;t.base=key;t.seeds=group;t.run();
        cerr<<"q "<<key[0]<<" labels "<<key.size()-1<<" states "<<t.done.size()<<" union "<<profiles.size()<<"\n";
    }
    for(int i=1;i<=5;++i)cerr<<i<<" "<<total[i]<<"\n";
    for(auto& p:profiles)for(unsigned i=0;i<p.size();i++)cout<<(i?" ":"")<<p[i]<<(i+1==p.size()?"\n":"");
}
