// Ivaj, with OpenAI Codex. Separate necessary-condition check for dissections.
// All failures are exact. If the optional node budget runs out, keep the state.
#include <algorithm>
#include <cassert>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <sstream>
#include <string>
#include <unordered_set>
#include <vector>
#ifdef NDEBUG
#error Assertions must be enabled
#endif
using namespace std;
using V=vector<int>;
using Options=vector<V>;
int calls[4]={},timeouts[4]={};
map<V,bool> cache;
int weight(int x,int d){return d==1?x:x*x;}

// One pass, marginal tests only. A rectangle of width s has exactly
// one incidence in each congruence class modulo s across the layers.
bool marginal(int q,const V& s,const V& stock,const Options& options){
    if(options.empty())return false;
    for(int a=0;a<int(s.size());a++){
        int lo=stock[a],hi=0;
        for(auto& row:options){lo=min(lo,row[a]);hi=max(hi,row[a]);}
        if(((q+s[a]-1)/s[a])*lo>stock[a] || (q/s[a])*hi<stock[a])return false;
    }
    return true;
}

// Store one queue per side, length s-1. The oldest entry is the
// number of pieces leaving after the current cross section.
bool exists(int q,const V& s,V stock,const Options& options,int d){
    ++calls[d];
    unordered_set<string> dead;
    int count=0;
    int k=s.size();
    vector<string> recent;
    for(int x:s)recent.emplace_back(x-1,'\0');
    auto go=[&](auto&& self,int t)->bool{
        if(t==q)return all_of(stock.begin(),stock.end(),[](int n){return n==0;});
        string key=to_string(t)+"|";
        V live(k);
        for(int i=0;i<k;i++){
            key+=char(stock[i]);key+=recent[i];
            live[i]=accumulate(recent[i].begin(),recent[i].end(),0);
        }
        if(dead.count(key))return false;
        if(++count>30000){++timeouts[d];return true;}
        for(auto& row:options){
            bool fit=true;
            for(int i=0;i<k;i++){
                int delta=row[i]-live[i];
                if(delta<0 || delta>stock[i] || (delta && t+s[i]>q)){fit=false;break;}
            }
            if(!fit)continue;
            auto old=recent;
            for(int i=0;i<k;i++){
                int delta=row[i]-live[i];
                stock[i]-=delta;
                if(s[i]>1)recent[i]=recent[i].substr(1)+char(delta);
            }
            if(self(self,t+1))return true;
            recent.swap(old);
            for(int i=0;i<k;i++)stock[i]+=row[i]-live[i];
        }
        dead.insert(key);return false;
    };
    return go(go,0);
}

bool possible(int q,const V& s,const V& n,int d);
bool plane(int q,const V& s,const V& n){
    V t,m,key{q};
    for(int i=0;i<int(s.size());i++)if(n[i]){
        t.push_back(s[i]);m.push_back(n[i]);
        key.push_back(s[i]);key.push_back(n[i]);
    }
    auto pos=cache.find(key);
    if(pos!=cache.end())return pos->second;
    bool ok=possible(q,t,m,2);
    return cache.emplace(key,ok).first->second;
}
bool possible(int q,const V& s,const V& n,int d){
    int k=s.size();
    V row(k);
    Options options;
    auto gen=[&](auto&& self,int i,int count,int need)->void{
        if(i==k){
            if(!need)options.push_back(row);
            return;
        }
        int unit=weight(s[i],d-1);
        int mx=min({n[i],need/unit,weight(q/s[i],d-1)-count});
        for(int j=0;j<=mx;j++){
            row[i]=j;
            self(self,i+1,count+j,need-unit*j);
        }
    };
    gen(gen,0,0,weight(q,d-1));
    if(!marginal(q,s,n,options))return false;
    if(d==3){
        options.erase(remove_if(options.begin(),options.end(),
                    [&](auto& v){return !plane(q,s,v);}),options.end());
        if(!marginal(q,s,n,options))return false;
    }
    return exists(q,s,n,options,d);
}
int main(int argc,char** argv){
    for(int a=1;a<argc;a++){
        ifstream f(argv[a]);assert(f);
        int count=0,kept=0;string line;
        while(getline(f,line)){
            istringstream in(line);
            int q,x,y;in>>q;
            assert(q>1 && q<10000);
            V s,n;long long volume=0;
            while(in>>x>>y){
                assert(n.empty()||x<s.back());
                assert(x>0 && x<q && y>0 && y<=54);
                s.push_back(x);n.push_back(y);
                volume+=1LL*x*x*x*y;
            }
            assert(volume==1LL*q*q*q);
            ++count;
            if(possible(q,s,n,3)){
                ++kept;
                cout<<line<<'\n';
            }
        }
        cerr<<argv[a]<<" tested "<<count<<" retained "<<kept<<" cumulative plane/cube schedules "
            <<calls[2]<<"/"<<calls[3]<<" cutoffs "<<timeouts[2]<<"/"<<timeouts[3]<<endl;
    }
}
