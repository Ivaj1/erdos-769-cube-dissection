// Build normalized cuboid aspect triples constructed with small numbers of cubes.
#include <iostream>
#include <vector>
#include <set>
#include <map>
#include <numeric>
#include <algorithm>
#include <array>
#include <tuple>
#include <cassert>
#include <cstdint>
using namespace std;
using Z=int64_t;
using Box=array<Z,3>;
using Face=pair<Z,Z>;
using Ratio=pair<Z,Z>; // extrusion height numerator / denominator relative to the primitive face
using Library=map<Face,vector<Ratio>>;
const int L=47;
set<Box> built[L+1];
Library lib[L+1];
Z peak=0;
Box normalize(Z x,Z y,Z z){
    Z g=gcd(gcd(x,y),z);
    Box b{x/g,y/g,z/g};sort(b.begin(),b.end());
    return b;
}
using Mask=uint64_t;
Library::size_type generated=0;
map<Box,Mask> byType;
vector<Box> oriented[L+1];
void wheel(int k){
    // Rotate so top+bottom cost no more than left+right.
    for(int m=1;m<=k-4;m++)
    for(int i=1;i<(k-m)/2;i++)
    for(int j=1;2*(i+j)<=k-m;j++){
        for(auto [cw,ch,cd]:oriented[m])
        for(auto [tw,th,td]:oriented[i]){
            if(tw*cd<=cw*td)continue;
            for(auto [bw,bh,bd]:oriented[j]){
                if(bw*cd<=cw*bd)continue;
                // Scale all rectangles to the same depth.
                Z d=cd*td*bd;
                Z u=cw*td*bd,v=ch*td*bd;
                Z left=tw*cd*bd-u,right=bw*cd*td-u;
                Z top=th*cd*bd,bottom=bh*cd*td;
                auto l=byType.find(normalize(left,bottom+v,d));
                if(l==byType.end())continue;
                auto r=byType.find(normalize(right,top+v,d));
                if(r==byType.end())continue;
                int rem=k-m-i-j;
                for(int p=1;p<rem;p++){
                    if((l->second>>p&1)&&(r->second>>(rem-p)&1)){
                        generated++;
                        built[k].insert(normalize(left+u+right,top+v+bottom,d));
                        break;
                    }
                }
            }
        }
    }
}
void make(bool pin){
    generated=0;
    peak=0;byType.clear();
    for(int k=1;k<=L;k++){oriented[k].clear();built[k].clear();lib[k].clear();}
    cout<<(pin?"full cuts and pinwheels":"full cuts")<<"\n";
    built[1].insert({1,1,1});
    for(int k=1;k<=L;k++){
        for(int i=1;i<=k/2;i++){
            int j=k-i;
            for(const auto &[u,t]:lib[i]){
                auto other=lib[j].find(u);
                if(other==lib[j].end())continue;
                auto [x,y]=u;
                for(auto [h,g]:t)for(auto [a,b]:other->second)
                    built[k].insert(normalize(x*g*b,y*g*b,h*b+a*g));
            }
        }
        if(pin)wheel(k);
        for(const auto& z:built[k]){
            Box v=z;
            do{oriented[k].push_back(v);}while(next_permutation(v.begin(),v.end()));
            byType[z]|=Mask(1)<<k;
            peak=max(peak,z[2]);
            for(int i=0;i<3;i++)if(i==0||z[i]!=z[i-1]){
                Z x=z[(i+1)%3],y=z[(i+2)%3];
                if(y<x)swap(x,y);
                Z g=gcd(x,y);
                lib[k][{x/g,y/g}].push_back({z[i],g});
            }
        }
        cout<<k<<" "<<built[k].size()<<" "<<(built[k].count({1,1,1})?"cube":"-")<<"\n";
    }
    cout<<"largest coordinate "<<peak<<" wheel matches "<<generated<<"\n";
}
int main(){
    make(false);
    vector<set<Box>> clean(built,built+L+1);
    make(true);
    int extras=0;
    for(int k=1;k<=L;k++)for(auto b:built[k])if(!clean[k].count(b))extras++;
    cout<<"extra normalized box-count pairs "<<extras<<"\n";
}
