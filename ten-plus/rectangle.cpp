// Exact enumeration of a cheap 2 by 1 tiled rectangle by one ordered coordinate network.
#include <cstdint>
#include <array>
#ifdef NDEBUG
#error Assertions must be enabled
#endif
#include <algorithm>
#include <iostream>
#include <map>
#include <vector>
#include <numeric>
#include <cassert>
#include <set>
using namespace std;
using Z=int64_t;
using List=vector<Z>;
int edges[9][9]{},in[9]{};
int V,M;
set<List> found;
Z trials=0, ordered=0;
void check(){
    ++trials;
    // Internal potentials times determinant obtained by fraction-free elimination.
    int n=V-2;
#ifdef MINORS
    // Separate determinant method. The two-axis aspect ratios are 2 and 1/2.
    auto determinant=[](Z m[8][8],int d){
        Z b[8][8];for(int i=0;i<d;i++)for(int j=0;j<d;j++)b[i][j]=m[i][j];
        Z denom=1,sign=1;
        for(int i=0;i<d;i++){
            int t=i;while(t<d&&!b[t][i])t++;
            if(t==d)return Z(0);
            if(t!=i){swap(b[t],b[i]);sign=-sign;}
            for(int j=i+1;j<d;j++)for(int k=i+1;k<d;k++){
                Z v=b[j][k]*b[i][i]-b[j][i]*b[i][k];
                assert(v%denom==0);b[j][k]=v/denom;
            }
            denom=b[i][i];
        }
        return sign*denom;
    };
    Z lap[8][8]{};
    for(int i=0;i<V;i++)for(int j=i+1;j<V;++j){
        Z d=edges[i][j];
        if(i)lap[i-1][i-1]+=d;
        lap[j-1][j-1]+=d;
        if(i)lap[i-1][j-1]=lap[j-1][i-1]=-d;
    }
    Z D=determinant(lap,n);
    assert(D>0);
    Z trees=determinant(lap,n+1);
    if(trees!=2*D && 2*trees!=D)return;
    Z y[10]={};
    y[n+1]=D;
    for(int i=1;i<=n;++i){
        Z backup[8];
        for(int j=0;j<n;j++){backup[j]=lap[j][i-1];lap[j][i-1]=-lap[j][n];}
        y[i]=determinant(lap,n);
        for(int j=0;j<n;j++)lap[j][i-1]=backup[j];
        if(y[i]<=y[i-1]||y[i]>=D)return;
    }
#else
    Z a[7][8]{};
    for(int i=1;i<=n;++i){
        for(int j=0;j<V;++j){
            int d=edges[min(i,j)][max(i,j)];
            a[i-1][i-1]+=d;
            if(j==V-1)a[i-1][n]=d;
            else if(j)a[i-1][j-1]-=d;
        }
    }
    Z D=1;
    for(int i=0;i<n;++i){
        Z p=a[i][i];assert(p>0);
        for(int j=0;j<n;++j)if(j!=i){
            for(int k=i+1;k<=n;++k){
                Z z=a[j][k]*p-a[j][i]*a[i][k];
                assert(z%D==0);a[j][k]=z/D;
            }
        }
        D=p;
    }
    Z y[10]={};
    y[n+1]=D;
    for(int i=1;i<=n;i++){
        y[i]=a[i-1][n];
        if(y[i]<=y[i-1]||y[i]>=D)return;
    }
#endif
    for(int i=1;i<=n;++i){
        Z z=0;
        for(int j=0;j<V;++j)z+=edges[min(i,j)][max(i,j)]*(y[i]-y[j]);
        assert(!z);
    }
    ordered++;
    Z total=0;
    for(int j=1;j<V;++j)total+=edges[0][j]*y[j];
    Z scale=(total==2*D?1:(2*total==D?2:0));if(!scale)return;
    Z W=0,g=D;
    List sizes;
    for(int i=0;i<V;++i)for(int j=i+1;j<V;++j)if(edges[i][j]){
        Z d=(y[j]-y[i])*scale;if(d>=D)return;W+=edges[i][j]*(D*100000/d);
        if(W>3400000)return;
        g=gcd(g,d);for(int k=0;k<edges[i][j];k++)sizes.push_back(d);
    }
    sort(sizes.begin(),sizes.end(),greater<Z>());

    sizes.insert(sizes.begin(),D);
    for(auto& d:sizes)d/=g;
    found.insert(sizes);
}
void build(int i,int j,int rest,int need,int missing){
    if(i==V-1){if(!rest && in[V-1]>=2)check();return;}
    if(rest<need+(V-2-i) || rest<missing)return;
    if(j==V){
        if(!need && in[i+1])build(i+1,i+2,rest,1,missing);
        return;
    }
    if(!i && j==V-1){build(i,V,rest,need,missing);return;}
    int hi=rest-(V-2-i);
    int lo=j==i+1&&!in[j]?1:0;
    if(j==V-1)lo=max(lo,need);
    if(i==V-2)lo=rest;
    int x=max(0,(j==V-1?2:1)-in[j]);
    for(int t=lo;t<=hi;t++){
        edges[i][j]=t;
        in[j]+=t;
        build(i,j+1,rest-t,max(0,need-t),missing-min(x,t));
        in[j]-=t;
        edges[i][j]=0;
    }
}
int main(int argc,char **argv){
    for(M=4;M<=13;++M){
        trials=ordered=0;
        for(V=3;V<=M/2+2;V++)build(0,1,M,2,V);
        cerr<<M<<" trials "<<trials<<" ordered "<<ordered<<" catalogs "<<found.size()<<"\n";
    }
    for(const auto& row:found){for(Z a:row)cout<<a<<" ";cout<<"\n";}
}
