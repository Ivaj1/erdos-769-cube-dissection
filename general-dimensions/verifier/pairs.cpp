// Every residue-compatible bijection, including permutations of repeated intervals.
// Ivaj, with OpenAI Codex assistance. Input is the independent orders program's output.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
#ifdef NDEBUG
#error Enable assertions
#endif
using Word=array<int,10>;
struct Axis {
    int n,h,p;Word edges{},delta{},res{};
    bool masks[1024]{};vector<int> strips;
    explicit Axis(string l){
        istringstream s(l);
        assert(s>>n>>h>>p);assert(n>=4&&n<=10&&h>=2&&h<=n&&p>=5&&p<=251);
        for(int i=0;i<n;i++){
            int a,b;assert(s>>a>>b);assert(0<=a&&a<b&&b<h);
            edges[i]=10*a+b;
        }
        for(int i=0;i<h;i++)assert(s>>res[i]);
        for(int i=0;i<n;i++){
            assert(s>>delta[i]);
            assert(delta[i]&&delta[i]==(res[edges[i]%10]-res[edges[i]/10]+p)%p);
        }
        for(int i=0;i+1<h;i++){
            int row=0;
            for(int j=0;j<n;j++)if(edges[j]/10<=i&&i<edges[j]%10)row|=1<<j;
            if(row)strips.push_back(row);
        }
        int t;while(s>>t){assert(0<t&&t<(1<<n));masks[t]=true;}
        assert(s.eof());
    }
};
struct Sweep {
    const Axis &L,&R;
    long long tested=0,matches=0;
    Word f{},inverse{};
    map<Word,int> identities{};
    static bool ok(const Axis& x,const Axis& y,const Word& perm){
        for(int m:x.strips){
            int z=0;
            for(;m;m&=m-1)z|=1<<perm[__builtin_ctz(unsigned(m))];
            if(!y.masks[z])return false;
        }
        return true;
    }
    // There is a unique multiplier for any completed permutation.
    // Test strips only at full depth. No width, symmetry or partial mask test.
    void enumerate(int i,int available,int ratio){
        if(i==L.n){
            tested++;
            if(!ok(L,R,f)||!ok(R,L,inverse))return;
            matches++;
            Word signature{};
            for(int j=0;j<L.n;j++)signature[j]=100*L.edges[j]+R.edges[f[j]];
            sort(signature.begin(),signature.end());
            identities[signature]++;
            return;
        }
        for(int m=available;m;m&=m-1){
            int j=__builtin_ctz(unsigned(m));
            if(i&&R.delta[j]!=ratio*L.delta[i]%L.p)continue;
            f[i]=j;inverse[j]=i;
            enumerate(i+1,available^(1<<j),i?ratio:R.delta[j]);
        }
    }
};
int main(){
    string line;
    vector<Axis> A;while(getline(cin,line))A.emplace_back(line);
    map<pair<int,int>,array<long long,3>> stat;
    for(int i=0;i<int(A.size());i++)for(int j=0;j<int(A.size());j++){
        const Axis &x=A[i],&y=A[j];
        if(x.n!=y.n||x.p!=y.p)continue;
        assert(x.delta[0]==1);
        Sweep s{x,y};
        s.enumerate(0,(1<<x.n)-1,0);
        auto&t=stat[{x.n,x.p}];
        t[0]+=s.tested;t[1]+=s.matches;t[2]+=s.identities.size();
        for(const auto&[k,c]:s.identities){
            cout<<i<<" "<<j<<" "<<c;
            for(int h:k)if(h)cout<<" "<<h;
            cout<<"\n";
        }
    }
    for(auto [k,t]:stat)cerr<<k.first<<" "<<k.second<<" "<<t[0]<<" "<<t[1]<<" "<<t[2]<<"\n";
}
