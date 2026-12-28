// Second calculation of the small grid-growth factors, ignoring geometry.
// Use all unordered edge multisets, then a degree test and determinants by expansion.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <numeric>
#ifdef NDEBUG
#error Assertions required
#endif
#include <vector>
#include <set>
#include <array>
#include <map>
using namespace std;
using V=vector<int>;
set<V> seen;
int M;
struct Matrix { long long L[6][6]{}; };
long long minor_det(const Matrix&m, int rows, int cols){
    if(!rows) return 1;
    int i=__builtin_ctz(rows), sign=1;
    long long t=0;
    for(int bits=cols; bits; bits&=bits-1){
        int j=__builtin_ctz(bits);
        if(m.L[i][j])t+=sign*m.L[i][j]*minor_det(m,rows^(1<<i),cols^(1<<j));
        sign=-sign;
    }
    return t;
}
struct Enumeration{
    int n, count=0;
    long long best=0;
    Matrix g;
    void enumerate(int l,int r,int more){
        if(!more){
            for(int i=0;i<n;++i)if(g.L[i][i]<2 || (i && g.L[i-1][i-1]>g.L[i][i]))return;
            ++count;
            int mask=(1<<(n-1))-1;
            long long determinant=minor_det(g,mask,mask);
            if(!determinant)return;
            assert(determinant>0);
            int det=determinant;
            set<V> sols;
            sols.insert(V(n,0));
            for(int i=0;i<n-1;++i){
                V c(n,0);
                for(int j=0;j<n-1;j++)c[j]=(((i+j)%2?-1:1)*minor_det(g,mask^(1<<i),mask^(1<<j))%det+det)%det;
                if(sols.count(c))continue;
                vector<V> todo(sols.begin(),sols.end());
                for(auto v:todo){
                    while(true){
                        for(int j=0;j<n;j++)v[j]=(v[j]+c[j])%det;
                        if(!sols.insert(v).second)break;
                    }
                }
                if(sols.size()==det)break;
            }
            assert(sols.size()==det);
            for(auto&v:sols){
                int common=det;
                for(int i:v)common=gcd(common,i);
                bool good=true;V t{det/common};
                for(int i=0;i<n;i++)for(int j=0;j<i;j++)if(g.L[i][j]){
                    int x=abs(v[i]-v[j]);
                    if(!x)good=false;
                    t.insert(t.end(),-g.L[i][j],min(x,det-x)/common);
                }
                if(!good)continue;
                sort(t.begin()+1,t.end());
                seen.insert(t);
            }
            return;
        }
        for(int i=l;i<n-1;++i)for(int j=i==l?r:i+1;j<n;++j){
            ++g.L[i][i];++g.L[j][j];--g.L[i][j];--g.L[j][i];
            enumerate(i,j,more-1);
            --g.L[i][i];--g.L[j][j];++g.L[i][j];++g.L[j][i];
        }
    }
};
int main(int argc,char**argv){
    for(M=4;M<=(argc>1?atoi(argv[1]):10);++M){
        seen.clear();
        for(int a=1;a<=M/2;++a){
            Enumeration obj{};
            obj.n=a+1;
            obj.enumerate(0,1,M);
        }
        int mx=0;long long flips=0;
        for(auto &v:seen){
            cout<<M;
            for(int i:v)cout<<' '<<i;
            cout<<'\n';
            long long mult=1;
            int f=v[0];
            for(int i=1,j;i<=M;i=j){
                j=i+1;while(j<=M&&v[j]==v[i])j++;
                if(2*v[i]!=f)mult*=j-i+1;
            }
            flips+=mult;
            mx=max(mx,f);
        }
        cerr<<M<<" patterns "<<seen.size()<<" max f "<<mx<<" signs "<<flips<<"\n";
    }
}
