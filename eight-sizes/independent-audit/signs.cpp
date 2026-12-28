// Verify the omissions in the two path-rank tables by an exhaustive two-cover
// decision, without the recursion limit or branching order of the generator.
#include <bits/stdc++.h>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
using Vec=vector<int>;
using Bits=bitset<1024>;
const int prime=100003; // > 10^(10/2)
int m,f;
bool full_rank(const Vec &v){
    vector<array<int64_t,10>> mat(v.size());
    int rank=0;
    for(int j=0;j<m;++j)for(int i=0;i<int(v.size());i++)mat[i][j]=(v[i]>>j)&1;
    for(int j=m-1;j>=0;--j){
        int idx=rank;
        while(idx<int(v.size())&&!mat[idx][j])idx++;
        if(idx==int(v.size()))return false;
        swap(mat[rank],mat[idx]);
        for(int i=rank+1;i<int(v.size());i++)if(mat[i][j]){
            for(int h=0;h<j;h++)
                mat[i][h]=(mat[i][h]*mat[rank][j]-mat[rank][h]*mat[i][j])%prime;
        }
        ++rank;
    }
    return true;
}
bool feasible(const Vec& x,int cap){
    Vec rows;
    int total=1<<m,s[1024]={};
    bool small=false;
    for(int mask=1;mask<total;mask++){
        s[mask]=s[mask&(mask-1)]+x[countr_zero(unsigned(mask))];
        if(s[mask]%f)continue;
        int h=popcount(unsigned(mask));
        if(h>cap)continue;
        if(h*h<=m)small=true;
        rows.push_back(mask);
    }
    if(!small||rows.size()<size_t(m)||!full_rank(rows))return false;
    vector<Bits> conflict(rows.size());
    vector<Bits> need(m);
    for(int i=0;i<int(rows.size());i++){
        for(int j=0;j<m;++j)if(rows[i]>>j&1)need[j].set(i);
        for(int j=0;j<i;j++)if(popcount(unsigned(rows[i]&rows[j]))>1){
            conflict[i].set(j);conflict[j].set(i);
        }
        conflict[i].set(i);
    }
    // Choose a cover in the first direction. Every uncovered tile needs
    // a row in the second direction, even before the first cover is ready.
    vector<Vec> options(m);
    for(int i=0;i<int(rows.size());i++){
        bool viable=true;
        for(const Bits& b:need)if((b&~conflict[i]).none()){viable=false;break;}
        if(viable)for(int j=0;j<m;++j)if(need[j][i])options[j].push_back(i);
    }
    function<bool(int,Bits)> choose=[&](int missing,Bits blocked){
        if(!missing)return true;
        int j=-1;
        for(int h=0;h<m;h++)if(missing>>h&1)
            if(j<0||options[h].size()<options[j].size())j=h;
        for(int z:options[j]){
            Bits now=blocked|conflict[z];
            if(any_of(need.begin(),need.end(),[&](Bits b){return (b&~now).none();}))continue;
            if(choose(missing&~rows[z],now))return true;
        }
        return false;
    };
    return choose(total-1,{});
}
int main(int argc,char**argv){
    assert(argc==2);
    for(int j=2;j*j<=prime;j++)assert(prime%j);
    string path=string(argv[1])+"/";
    ifstream in(path+"unsigned10.txt"), signed_rows(path+"rank.txt"), ceil(path+"ceilings.txt");
    map<Vec,int> table;
    int n=0,tests=0,checked=0,omitted=0;
    while(signed_rows>>m>>f){
        Vec key={m,f};
        for(int i=0;i<m;i++){int a;assert(signed_rows>>a);key.push_back(a);}
        int u,v,h=2;
        if(m!=5){assert(ceil>>u>>v>>h);assert(m==u&&f==v&&h>=2&&h<=6);}
        assert(table.emplace(key,h).second);
    }
    while(in>>m>>f){
        assert(4<=m&&m<=10);
        Vec x(m),a(m);
        for(auto& b:a){assert(in>>b);}
        // Split each block of identical unoriented residues between signs.
        for(int z=0;z<(1<<m);++z){
            bool canonical=true;
            int g=f,B=0;
            for(int j=0;j<m;++j){
                if(z>>j&1){
                    if(2*a[j]==f){canonical=false;break;}
                    x[j]=f-a[j];
                }else{
                    if(j&&a[j-1]==a[j]&&x[j-1]!=a[j]){canonical=false;break;}
                    x[j]=a[j];
                }
                g=gcd(g,2*x[j]);B+=x[j]*x[j];
            }
            if(!canonical)continue;
            ++n;
            if(B%(f*g))continue;
            ++tests;
            Vec key={m,f};key.insert(key.end(),x.begin(),x.end());
            auto it=table.find(key);
            if(it==table.end()){
                int cap=0;
                for(int h=1;h<=min(m,6);++h)
                    if(h==m||(37-h*h)*(37-h*h)>(m-h)*(m-h)*(m-h))cap=h;
                assert(!feasible(x,cap));++omitted;
            }else{
                if(it->second>2)assert(!feasible(x,it->second-1));
                table.erase(it);++checked;
            }
        }
    }
    assert(table.empty()&&checked==18650);
    cout<<"sign choices "<<n<<" congruent "<<tests<<" justified omissions "<<omitted<<" retained "<<checked<<endl;
    cout<<"All path ceiling lower bounds checked with unrestricted cover searches."<<endl;
}
