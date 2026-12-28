// Finite extension by a planar section with at most thirteen new squares.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <functional>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <vector>
using namespace std;
using Z=int64_t;
using Wide=__int128_t;
using Sizes=vector<Z>; // Q, ordered inner sides
template<class T> T sq(T a){return a*a;}
template<class T> T cube(T a){return a*a*a;}
static constexpr int H=5;
struct Row{
    int v[H]={}; Z rhs=0; int total=0;
};
using Vec=array<Z,H>;
Z det(const Vec m[],int n){
    if(n==1)return m[0][0];
    if(n==2)return m[0][0]*m[1][1]-m[0][1]*m[1][0];
    if(n==3)return m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])
               +m[0][1]*(m[1][2]*m[2][0]-m[1][0]*m[2][2])
               +m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]);
    Z out=0;
    for(int j=0;j<n;j++){
        Vec tmp[H];
        for(int i=1;i<n;i++)
            for(int z=0;z<n;z++)if(z!=j)tmp[i-1][z-(z>j)]=m[i][z];
        out+=(j%2?-1:1)*m[0][j]*det(tmp,n-1);
    }
    return out;
}
static constexpr int K=47;
static int maxSquare(int left){int i=0;while(cube(i+1)<=sq(left))++i;return i;}
set<Z> residues(const Sizes& a) {
    set<Z> out;
    function<void(int,Z,int)> add=[&](int i,Z rem,int free){
        if(i==(int)a.size()){out.insert(rem);return;}
        for(;free>=0 && rem>0;rem-=a[i],--free)add(i+1,rem,free);
    };
    add(1,a[0],K-1);return out;
}
bool compat(const Row &a,const Row &b,int l){
    Z delta=0;bool neg=false,pos=false;
    for(int i=0;i<l;i++){
        delta+=a.v[i]*b.rhs-b.v[i]*a.rhs;
        neg|=delta<0;pos|=delta>0;
    }
    return neg&&pos;
}
static Z numSystems=0,numPos=0,numArea=0;
struct Extend {
    Sizes old;
    int l,limit;
    set<Z> left;
    vector<Row> rows;
    Row chosen[H];
    set<Sizes> answers;
    set<Sizes> investigated;
    Extend(Sizes a,int ell): old(a),l(ell),limit(maxSquare(K+1-int(a.size()))),left(residues(a)){}
    void form(Row &r,int i,int rest) {
        if(i==l) {
            if(r.total==0)return;
            for(Z b:left){r.rhs=b;rows.push_back(r);}
            return;
        }
        for(int j=0;j<=rest;j++){
            r.v[i]=j;r.total+=j;
            form(r,i+1,rest-j);
            r.total-=j;
        }
    }
    bool area(const Sizes& S,int i,Z rem,int free,int count){
        if(i==(int)S.size())return rem==0;
        Z d=S[i]; int minn=i<=l;
        int maxn=int(min<Z>({free,rem/(d*d),sq(S[0]/d)}));
        if(i<=l)maxn=min(maxn,limit-count);
        for(int u=minn;u<=maxn;u++)
            if(area(S,i+1,rem-u*d*d,free-u,count+u))return true;
        return false;
    }
    void solve(){
        numSystems++;
        Vec mat[H];
        for(int i=0;i<l;i++)for(int j=0;j<l;j++)mat[i][j]=chosen[i].v[j];
        Z d=det(mat,l);
        if(!d)return;
        Z scale=abs(d);
        Sizes s{old[0]*scale}; Z g=scale;
        for(int j=0;j<l;j++){
            for(int i=0;i<l;i++)mat[i][j]=chosen[i].rhs;
            Z t=(d>0?1:-1)*det(mat,l);
            for(int i=0;i<l;i++)mat[i][j]=chosen[i].v[j];
            if(t<=0||t>=s.back())return;
            for(int u=1;u<(int)old.size();u++)if(old[u]*scale==t)return;
            s.push_back(t);g=gcd(g,t);
        }
        for(int u=1;u<(int)old.size();u++)s.push_back(old[u]*scale);
        for(auto& x:s)x/=g;
        numPos++;
        if(!investigated.insert(s).second)return;
        if(!area(s,1,sq(s[0]),K,0))return;
        numArea++;
        sort(s.begin()+1,s.end(),greater<Z>());
        if(s.size()>2 && s[1]+s[2]>s[0])return;
        answers.insert(s);
    }
    void search(int depth,int first,array<int,H> mx){
        if(depth==l){solve();return;}
        for(int h=first;h<(int)rows.size();h++){
            const Row& r=rows[h];
            if(depth==0 && r.total>3)break;
            bool ok=true;
            array<int,H> updated=mx;int sum=0;
            for(int i=0;i<l;i++)sum+=max(1,updated[i]=max(updated[i],r.v[i]));
            if(sum>limit)continue;
            for(int i=0;i<depth;i++)if(!compat(chosen[i],r,l)){ok=false;break;}
            if(!ok)continue;
            chosen[depth]=r;
            search(depth+1,h+1,updated);
        }
    }
    set<Sizes> run(){
        Row r;form(r,0,limit);
        sort(rows.begin(),rows.end(),[](auto &a,auto &b){return a.total<b.total;});
        search(0,0,{});
        return move(answers);
    }
};
using Profiles=vector<pair<Sizes,Sizes>>;
void volume(const Sizes& s, Sizes& n, int i,int free,Z rest, Profiles& out){
    int r=int(s.size())-1;Z q=s[0],x=s[i];
    if(i==r-1){
        Z y=s[r],num=rest-free*cube(y),den=cube(x)-cube(y);
        if(num<=0||num%den)return;
        Z a=num/den, b=free-a;
        if(b<1||K-b>cube(q/x)||K>cube(q/y))return;
        n[i]=a;n[r]=b; Z area=0;
        for(int j=1;j<=r;j++)area+=n[j]*sq(s[j]);
        if(area<2*q*q)return;
        out.push_back({s,n});return;
    }
    int hi=min<Z>({free-(r-i),cube(q/x)-K+free,rest/cube(x)});
    for(int count=1;count<=hi;count++){
        Z next=rest-count*cube(x);
        if(next>(free-count)*cube(s[i+1]))continue;
        if(next<(free-count)*cube(s[r]))break;
        n[i]=count;
        volume(s,n,i+1,free-count,next,out);
    }
}
int main(){
    vector<set<Sizes>> possible(5);
    possible[0].insert({1});
    for(int i=0;i<4;i++){
        cerr<<"stage "<<i<<" starts "<<possible[i].size()<<"\n";
        for(int j=1;i+j<=4;j++){
            numSystems=numPos=numArea=0;
            set<Sizes> tmp;
            for(auto &s:possible[i]){
                auto next=Extend(s,j).run();
                tmp.insert(next.begin(),next.end());
            }
            possible[i+j].insert(tmp.begin(),tmp.end());
            cerr<<" +"<<j<<" tries "<<numSystems<<" distinct "<<tmp.size()<<" maxq "<<(tmp.empty()?0:tmp.rbegin()->at(0))<<" total "<<possible[i+j].size()<<"\n";
        }
    }
    for(int i=2;i<=4;i++){
        Profiles out;Sizes n(i+1);
        for(auto &s:possible[i]){
            if(s[0]>=4*s[1]||s[0]>=9*s[2])continue;
            volume(s,n,1,K,cube(s[0]),out);
        }
        cerr<<i<<" sizes "<<out.size()<<" preliminary profiles\n";
        for(auto &[s,m]:out){
            cout<<s[0];for(int j=1;j<=i;j++)cout<<" "<<s[j]<<" "<<m[j];cout<<"\n";
        }
    }
}