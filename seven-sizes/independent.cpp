// Second calculation of the small grid-growth factors, ignoring geometry.
// Use all unordered edge multisets, then a degree test and determinants by expansion.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <numeric>
#ifdef NDEBUG
#error Assertions required
#endif
using namespace std;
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
            long long d=determinant;
            for(int i=0;i<n-1 && d>1;++i)for(int j=0;j<=i && d>1;++j)
                d=gcd(d,minor_det(g,mask^(1<<i),mask^(1<<j)));
            best=max(best,determinant/d);
            return;
        }
        for(int i=l;i<n-1;++i)for(int j=i==l?r:i+1;j<n;++j){
            ++g.L[i][i];++g.L[j][j];--g.L[i][j];--g.L[j][i];
            enumerate(i,j,more-1);
            --g.L[i][i];--g.L[j][j];++g.L[i][j];++g.L[j][i];
        }
    }
};
int main(){
    for(int m=5;m<=11;++m){
        cout<<m<<" [";
        for(int a=1;a<=m/2;++a){
            Enumeration obj{};
            obj.n=a+1;
            obj.enumerate(0,1,m);
            if(a>1)cout<<", ";
            cout<<"("<<obj.count<<", "<<obj.best<<")";
        }
        cout<<"]\n";
    }
}
