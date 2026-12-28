// Check every straight-line lower bound by ruling out the largest forbidden
// ceiling. Explicit lists, both orientations, no visit or list-size cutoff.
#include <bits/stdc++.h>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
using Rows=vector<int>;
struct Problem{
    int m,f;
    array<int,10> r{};
    vector<int> primes;
    long long nodes=0;
    // Gaussian elimination on the augmented system, one equation per tile.
    bool spans(const Rows &rows,int p){
        int n=rows.size();
        vector<Rows> a(m,Rows(n+1));
        for(int i=0;i<m;i++){
            for(int j=0;j<n;j++)a[i][j]=(rows[j]>>i)&1;
            a[i][n]=r[i]%p;
        }
        int rank=0;
        for(int j=0;j<n&&rank<m;j++){
            int h=rank;
            while(h<m&&!a[h][j])h++;
            if(h==m)continue;
            swap(a[rank],a[h]);
            for(int i=rank+1;i<m;i++)if(a[i][j]){
                for(int k=j+1;k<=n;k++)a[i][k]=(a[i][k]*a[rank][j]-a[rank][k]*a[i][j])%p;
            }
            rank++;
        }
        for(int i=rank;i<m;i++)if(a[i][n])return false;
        return true;
    }
    bool cover(Rows A,Rows B){
        nodes++;
        const int all=(1<<m)-1;
        for(;;){
            size_t old=A.size()+B.size();
            for(int dir=0;dir<2;dir++){
                erase_if(A,[&](int a){
                    int reach=0;
                    for(int b:B)if(popcount(unsigned(a&b))<=1)reach|=b;
                    return reach!=all;
                });
                swap(A,B);
            }
            if(A.empty()||B.empty())return false;
            if(A.size()+B.size()==old)break;
        }
        for(int p:primes)if(!spans(A,p)||!spans(B,p))return false;
        // A compulsory companion contains the whole projection of a tile.
        // Find directed cycles by breadth-first closure from each vertex.
        int next[10]={},reach[10]={};
        for(int i=0;i<m;i++)for(const auto* side:{&A,&B}){
            int common=all;
            for(int v:*side)if(v&(1<<i))common&=v;
            next[i]|=common;
        }
        for(int i=0;i<m;i++){
            int todo=1<<i;
            while(todo){
                int j=countr_zero(unsigned(todo));reach[i]|=1<<j;
                todo=(todo|next[j])&~reach[i];
            }
            for(int j=0;j<i;j++)if((reach[i]>>j&1)&&(reach[j]>>i&1)&&r[i]!=r[j])return false;
        }
        int pair=0,best=0;
        for(int i=0;i<m;i++)for(int j=i+1;j<m;j++){
            int u=(1<<i)|(1<<j);
            auto has=[&](int a){return (a&u)==u;};
            int x=count_if(A.begin(),A.end(),has), y=count_if(B.begin(),B.end(),has);
            if(x&&y&&x+y>best)best=x+y,pair=u;
        }
        if(pair){
            auto remove_pair=[&](Rows v){
                erase_if(v,[&](int a){return (a&pair)==pair;});
                return v;
            };
            return cover(remove_pair(A),B)||cover(A,remove_pair(B));
        }
        if(m<=9){
            // Enumerate two disjoint nonempty sets of plus and minus entries.
            for(int pos=1;pos<all;pos++)for(int neg=all^pos;neg;neg=(neg-1)&(all^pos)){
                auto score=[&](int v){return popcount(unsigned(v&pos))-popcount(unsigned(v&neg));};
                if(any_of(A.begin(),A.end(),[&](int a){return score(a)<0;}))continue;
                if(any_of(B.begin(),B.end(),[&](int b){return score(b)>0;}))continue;
                auto strict=[&](int a){return score(a)!=0;};
                size_t k=erase_if(A,strict);k+=erase_if(B,strict);
                if(k)return cover(A,B);
            }
        }
        return true;
    }
    bool possible(int h){
        for(int p=2,u=f;u>1;p++)if(u%p==0){
            primes.push_back(p);
            do{u/=p;}while(u%p==0);
        }
        Rows rows;
        for(int mask=1;mask<(1<<m);mask++){
            if(popcount(unsigned(mask))>h)continue;
            int s=0;
            for(int i=0;i<m;i++)if(mask>>i&1)s+=r[i];
            if(s%f==0)rows.push_back(mask);
        }
        return cover(rows,rows);
    }
};
int main(int argc,char**argv){
    assert(argc==2);
    string ref=string(argv[1])+"/";
    ifstream data(ref+"rank.txt"), thresholds(ref+"dual.txt");assert(data&&thresholds);
    int m,f,h;
    map<pair<int,int>,int> limits;
    while(thresholds>>m>>f>>h)limits[{m,f}]=h;
    int checked=0,omitted=0,cnt=0;
    long long visited=0;
    while(data>>m>>f){
        Problem P{m,f};
        for(int i=0;i<m;i++)assert(data>>P.r[i]);
        if(m==5)continue; // separate geometric exclusion
        cnt++;
        auto a=limits.find({m,f});
        int cap=a==limits.end()?6:a->second-1;
        for(;cap>=2;cap--){
            int b=37-cap*cap,r=m-cap;
            if(r>=0&&(cap*cap<m||b*b*(cap-1)>=cap*r*r*r))break;
        }
        if(cap<2)continue;
        assert(!P.possible(cap));
        checked++;visited+=P.nodes;omitted+=a==limits.end();
    }
    assert(cnt==18649);
    cout<<"signed lists "<<cnt<<" nontrivial bounds "<<checked<<" of which missing factors "<<omitted<<endl;
    cout<<"branches "<<visited<<" all excluded at the largest forbidden straight-line ceiling"<<endl;
}
