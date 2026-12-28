// Standalone checker for a sorted binary list. No generation routines linked.
#include<bits/stdc++.h>
using namespace std;
#ifdef NDEBUG
#error assertions required
#endif
int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==4&&std::endian::native==std::endian::little);
    int K=atoi(argv[1]), r=atoi(argv[2]), idx=atoi(argv[3]);
    assert(r==8||r==9);
    ifstream file("tri.txt");assert(file);
    using Vec=vector<int>;
    map<Vec,vector<Vec>> initial;
    string line;
    while(getline(file,line)){
        istringstream s(line);int q,c,a,n;s>>q>>c;Vec k{q},v;
        while(s>>a>>n){k.push_back(a);v.push_back(n);}
        initial[k].push_back(v);
    }
    auto [seed,stocks]=*next(initial.begin(),idx-1);
    array<unsigned short,19> v{},prev{};
    int count=0,mx=0,nq=0;
    for(;;){
        cin.read((char*)v.data(),(1+2*r)*2);
        if(!cin.gcount()){assert(cin.eof());break;}
        assert(cin.gcount()==(1+2*r)*2&&v>prev);
        int q=v[0],g=q,k=0;long long volume=0;
        assert(q%seed[0]==0);
        Vec actual;
        for(int j=0;j<r;j++){
           int a=v[2*j+1],n=v[2*j+2];
           assert(a>0&&n>0&&a<(j?v[2*j-1]:q));
           g=gcd(g,a);k+=n;volume+=1LL*n*a*a*a;
           assert(k<=1LL*(q/a)*(q/a)*(q/a));
           if(actual.size()+1<seed.size()&&seed[actual.size()+1]*q==seed[0]*a)actual.push_back(n);
        }
        assert(actual.size()+1==seed.size()&&g==1&&volume==1LL*q*q*q&&k==K);
        bool ok=false;
        for(auto &v:stocks)if(inner_product(v.begin(),v.end(),actual.begin(),true,logical_and<bool>{},less_equal<int>{}))ok=true;
        assert(ok);
        count++;mx=max(mx,q);nq+=prev[0]!=q;prev=v;
    }
    cout<<count<<" "<<mx<<" "<<nq<<"\n";
}
