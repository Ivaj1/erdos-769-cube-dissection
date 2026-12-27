// Count necessary size profiles in dimension 3. C++17, no external libraries.
// This is an upper set of feasible profiles, never a proof of existence.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
using I=int64_t;
struct Row { I x,y,z; };
I cube(I a) { return a*a*a; }
I dot(Row u,Row v){return u.x*v.x+u.y*v.y+u.z*v.z;}
Row diff(Row u,Row v){return {u.x-v.x,u.y-v.y,u.z-v.z};}
Row cross(Row u,Row v){return {u.y*v.z-u.z*v.y,u.z*v.x-u.x*v.z,u.x*v.y-u.y*v.x};}
using Profile=array<I,7>;
set<Profile> profiles;
set<array<I,4>> tried;
void test(Row p,Row sides,int r){
    I q=dot(p,sides);
    if(q<0){q=-q; sides=diff({0,0,0},sides);}
    auto [a,b,c]=sides;
    if(!(q>a&&a>b&&b>c&&((r==3&&c>0)||(r==2&&c==0))))return;
    I g=gcd(a,gcd(b,c)); q/=g;a/=g;b/=g;c/=g;
    if(q/a>3||q/b>8|| (q%a&&q%b&&(r==2||q%c)))return;
    if(!tried.insert({q,a,b,c}).second)return;
    for(I i=1;i<=cube(q/a);++i){
        I left=cube(q)-i*cube(a);
        if(left<=0) break;
        if(left>(47-i)*cube(b))continue;
        if(q%a && (47-i)*b*b<q*q)continue;
        I maxj=min({47-i-(r==3),cube(q/b)-i,left/cube(b)});
        for(I j=1;j<=maxj;++j){
            I rest=left-j*cube(b);
            if(r==2 && rest)continue;
            if(r==3 && (rest<=0||rest>(47-i-j)*cube(c)||rest%cube(c)))continue;
            I k=r==2?0:rest/cube(c);
            if(c && k+i+j>cube(q/c))continue;
            if(i*a*a+j*b*b+k*c*c<2*q*q)continue;
            profiles.insert({i+j+k,q,a,b,c,i,j});
        }
    }
}
int main(){
    vector<Row> rows,shortrows;
    for(I x=0;x<=3;x++)for(I y=0;y<=8;y++)for(I z=0;z<=45;z++){
        I l=x+y+z;
        if(l<2||l>47)continue;
        rows.push_back({x,y,z});
        if(l<=3)shortrows.push_back({x,y,z});
    }
    for(Row p:shortrows){
        for(size_t i=0;i<rows.size();i++){
            Row u=diff(rows[i],p);
            if(!p.z&&!rows[i].z)test(p,{u.y,-u.x,0},2);
            for(size_t j=0;j<i;j++)test(p,cross(u,diff(rows[j],p)),3);
        }
    }
    cout<<"rows "<<rows.size()<<" short "<<shortrows.size()<<" candidate ratios "<<tried.size()<<" profiles "<<profiles.size()<<"\n";
    for(auto [n,q,a,b,c,i,j]:profiles) cout<<n<<" Q="<<q<<" : "<<i<<"x"<<a<<" "<<j<<"x"<<b<<" "<<n-i-j<<"x"<<c<<"\n";
}
