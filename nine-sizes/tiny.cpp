// Inventory-only test for the first three grids. No prior schedule limits.
#include<bits/stdc++.h>
using namespace std;
namespace projection {
#define main unused_moment
#include "moment.cpp"
#undef main
}
using I=long long;
I cube(I x){return x*x*x;}
int Q,s[15],v[15],r;
vector<array<int,15>> anchors;
set<array<int,15>> out;
long long a,b,c;
void solve(int i,int left,int volume,int n){
    if(volume<left||volume>left*cube(i)||left<10-n)return;
    if(i==1){
        if(left!=volume||n+(left>0)<10)return;
        v[1]=left;v[0]=Q;
        ++a;
        for(auto&u:anchors){
            bool ok=true;
            for(int t=1;t<=Q-10+1;t++)if(v[t]<u[t])ok=false;
            if(!ok)continue;
            b++;
            projection::q=Q;projection::r=0;
            int h=0;
            for(int j=Q-9;j>=1;--j)if(v[j]){
                assert(h<projection::R);
                projection::s[h]=j;projection::n[h]=v[j];h++;
            }
            projection::r=h;assert(h<=12);
            if(projection::test()==0){
                array<int,15> z{};copy_n(v,15,z.begin());
                int g=Q;for(int j=1;j<=Q-9;j++)if(z[j])g=gcd(g,j);if(g!=1)return;
                out.insert(z);
            }
            break;
        }
        return;
    }
    for(int k=0;k<=left&&k*cube(i)<=volume&&47-left+k<=cube(Q/i);k++){
       if(k)for(int j=i+1;j<=Q-9;j++)if(v[j]&&j+i>Q)return;
       v[i]=k;
       solve(i-1,left-k,volume-k*cube(i),n+(k>0));
    }
}
int main(){
 for(Q=20;Q<=22;Q++){
  ifstream fin("tri.txt");assert(fin);
  string l;anchors.clear();out.clear();a=b=c=0;
  while(getline(fin,l)){
    int q,d,s,n;istringstream in(l);in>>q>>d;
    if(Q%q)continue;
    array<int,15> u{};bool ok=true;
    while(in>>s>>n)if(s*(Q/q)>Q-9)ok=false;else u[s*(Q/q)]=n;
    if(ok)anchors.push_back(u);
  }
  fill_n(v,15,0);solve(Q-9,47,Q*Q*Q,0);
  cerr<<Q<<" "<<a<<" "<<b<<" "<<out.size()<<"\n";
  for(auto&z:out){
    cout<<Q;
    for(int j=Q-9;j>=1;j--)if(z[j])cout<<" "<<j<<" "<<z[j];
    cout<<"\n";
  }
 }
}
