// Independent stack check using a calendar of future coverage and no timeouts.
// Input: Q then 2..5 pairs (side, count) in decreasing order, valid profiles.
#include <iostream>
#include <sstream>
#include <array>
#include <vector>
#include <map>
#include <set>
#include <algorithm>
#include <cassert>
#include <string>
using namespace std;
using Hist=array<int,5>;
using Table=vector<Hist>;
int q,r; Hist s;
Table allParts(Hist stock,int power){
    Table out;
    auto rec=[&](auto &&self,int i,int rem,Hist x)->void{
        if(i==r){
            if(!rem)out.push_back(x);
            return;
        }
        int unit=(power==1?s[i]:s[i]*s[i]);
        for(int a=min(stock[i],rem/unit);a>=0;--a){
            x[i]=a;
            self(self,i+1,rem-unit*a,x);
        }
    };
    rec(rec,0,power==1?q:q*q,{});
    return out;
}
bool possible(Hist stock,const Table &opts){
    if(opts.empty())return false;
    for(int i=0;i<r;++i){
        int lo=1000,hi=0;
        for(auto&v:opts)lo=min(lo,v[i]),hi=max(hi,v[i]);
        if(hi*(q/s[i])<stock[i] || lo*((q+s[i]-1)/s[i])>stock[i])return false;
    }
    // Calendar contains the tiles already covering every remaining unit layer.
    // Once the first row is full it can be dropped, even if no expiry occurs.
    set<pair<Hist,Table>> seen;
    auto extend=[&](auto&&self,Hist left,const Table &a)->bool{
        if(a.empty())return left==Hist{};
        if(!seen.emplace(left,a).second)return false;
        int length=int(a.size());
        for(const auto&v:opts){
            bool ok=true;
            Hist next=left;
            for(int i=0;i<r;++i){
                int new_items=v[i]-a[0][i];
                if(new_items<0 || new_items>left[i] || (new_items>0 && s[i]>length)){
                    ok=false;
                    break;
                }
                next[i]-=new_items;
            }
            if(!ok)continue;
            Table b(a.begin()+1,a.end());
            for(int i=0;i<r;++i)if(next[i]!=left[i]){
                for(int t=1;t<s[i];++t)b[t-1][i]+=left[i]-next[i];
            }
            if(self(self,next,b))return true;
        }
        return false;
    };
    return extend(extend,stock,Table(q));
}
int main(){
    string row;
    map<int,int> run;
    while(getline(cin,row)){
        istringstream f(row);
        int a,n;
        f>>q;
        Hist stock{};
        s={};r=0;
        while(f>>a>>n){
            assert(r<5);s[r]=a;stock[r++]=n;
        }
        Table eligible;
        for(auto& slice:allParts(stock,2)){
            if(possible(slice,allParts(slice,1)))eligible.push_back(slice);
        }
        if(possible(stock,eligible))cout<<row<<endl;
        run[r]++;
    }
    for(auto [k,v]:run)cerr<<k<<" sizes checked "<<v<<"\n";
}
