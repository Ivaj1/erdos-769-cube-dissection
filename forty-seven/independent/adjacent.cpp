// Check the recursive family independently by matching adjacent arms.
// Ivaj with OpenAI Codex. All dimensions below are positive integers.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <utility>
#include <vector>
#ifdef NDEBUG
#error Assertions must be enabled
#endif
using namespace std;
using Z=long long;
using Box=array<Z,3>;
using Ratio=pair<Z,Z>;
using List=vector<Box>;
Box primitive(Z x,Z y,Z z){
    assert(min({x,y,z})>0);
    Z d=gcd(gcd(x,y),z);
    Box b{x/d,y/d,z/d};
    sort(b.begin(),b.end());
    return b;
}
Ratio ratio(Z x,Z y){
    Z d=gcd(x,y);return {x/d,y/d};
}

void build(bool wheels){
    set<Box> possible[48];
    List order[48];
    map<Ratio,List> byHeight[48];
    possible[1].insert({1,1,1});
    for(int k=1;k<=47;k++){
        auto& current=possible[k];
        // Join along the first coordinate, matching height and depth.
        for(int i=1;i<k;i++)for(auto [x,y,z]:order[i]){
            auto it=byHeight[k-i].find(ratio(y,z));
            if(it==byHeight[k-i].end())continue;
            for(auto [a,b,c]:it->second)
                current.insert(primitive(c*x+z*a,c*y,c*z));
        }
        // Rotate a least-cost adjacent arm pair to the top and left.
        if(wheels)for(int m=1;m+4<=k;m++)for(auto [x,y,z]:order[m]){
            for(int i=1;2*(i+1)<=k-m;i++)for(auto [a,h,d]:order[i]){
                // Width L of the left arm, in units of 1/(z*d).
                Z L=a*z-x*d;
                if(L<=0)continue;
                Ratio orient=ratio(L,z*d);
                for(int j=1;2*(j+i)<=k-m;j++){
                    // Index with axes exchanged to find width L/(z*d).
                    auto it=byHeight[j].find(orient);
                    if(it==byHeight[j].end())continue;
                    for(auto [lh,lw,ld]:it->second){
                        // Now work with common depth D. Only the width of
                        // the right arm is unknown.
                        Z depth=z*d*ld, b=lh*z*d-y*d*ld, u=x*d*ld;
                        if(b<=0)continue;
                        Z rightH=(y*d+h*z)*ld, topW=a*z*ld;
                        int rem=k-m-i-j;
                        for(int cost=1;cost*2<=rem;cost++)for(bool bottom:{false,true}){
                            auto v=byHeight[cost].find(ratio(bottom?b:rightH,depth));
                            if(v==byHeight[cost].end())continue;
                            for(auto [w2,h2,d2]:v->second){
                                Z r=w2*depth-(bottom?u*d2:0);
                                if(r<=0)continue;
                                Box missing=bottom ? primitive(r,rightH*d2,depth*d2)
                                                   : primitive(r+u*d2,b*d2,depth*d2);
                                if(possible[rem-cost].count(missing))
                                    current.insert(primitive(topW*d2+r,(rightH+b)*d2,depth*d2));
                            }
                        }
                    }
                }
            }
        }
        for(auto b:current){
            cout<<int(wheels)<<' '<<k<<' '<<b[0]<<' '<<b[1]<<' '<<b[2]<<'\n';
            do{
                order[k].push_back(b);
                byHeight[k][ratio(b[1],b[2])].push_back(b);
            }while(next_permutation(b.begin(),b.end()));
        }
    }
}
int main(){build(false);build(true);}
