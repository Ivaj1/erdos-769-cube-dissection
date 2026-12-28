// Finite extension by a planar section with at most thirteen new squares.
#include <algorithm>
#include <array>
#include <cassert>
#ifdef NDEBUG
#error Assertions are required
#endif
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
static constexpr int H=6;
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
    Extend(const Sizes& a,int ell): old(a),l(ell),limit(maxSquare(K+1-int(a.size()))),left(residues(a)){}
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
    // A lower bound on the number of already classified tiles
    // always equals at least the number of classified labels.
    vector<int> oldArea;
    int planeCount[H+1]{};
    bool place(const Sizes& s,vector<Z>& heights,int left,int& budget){
        if(!left || --budget<0)return true; // An exhausted screen passes.
        auto it=min_element(heights.begin(),heights.end());
        Z x=it-heights.begin(), y=*it;
        Z avail=0;
        while(x+avail<s[0]&&heights[x+avail]==y)++avail;
        for(int i=1;i<(int)s.size();i++)if(planeCount[i]&&s[i]<=avail&&s[i]+y<=s[0]){
            --planeCount[i];
            fill(it,it+s[i],y+s[i]);
            bool ok=place(s,heights,left-1,budget);
            ++planeCount[i];
            fill(it,it+s[i],y);
            if(ok)return true;
        }
        return false;
    }
    bool area(const Sizes& S,int i,Z rem,int free,int count,Z energy=0){
        if(i==l+1){
            Z f=S[0]/old[0];
            if(rem%(f*f)||oldArea[rem/(f*f)]>free) return false;
            Z A=S[0]*S[0]-rem;
            Z T=K+1-int(old.size());
            if(Wide(A)*energy*energy>sq(Wide(S[0])*T*1000))return false;
            if (int(S.size())==6 && old.size()>1) return true;
        }
        if(i==(int)S.size()){
            if(rem)return false;
            vector<Z> h(S[0]);
            int budget=1500;
            return place(S,h,K-free,budget);
        }
        Z d=S[i]; int minn=i<=l;
        int maxn=int(min<Z>({free,rem/(d*d),sq(S[0]/d)}));
        if(i<=l)maxn=min(maxn,limit-count);
        for(int u=minn;u<=maxn;u++){
            planeCount[i]=u;
            if(area(S,i+1,rem-u*d*d,free-u,count+u,energy+u*(S[0]*1000/d)))return true;
        }
        return false;
    }
    // For a prefix of l-1 independent rows, solve for the l gaps
    // x_i - x_(i+1) as an affine function of one free gap.
    Vec aa{},bb{};
    Z dd=0;
#ifdef MINORS
    // The rank test uses the same gaps as the elimination but obtains its
    // coefficients from ordinary Laplace determinants, with an independent
    // free-column choice. Reversing the free-column order is harmless.
    bool pencil(){
        if(l==1){dd=aa[0]=1;bb[0]=0;return true;}
        Vec mat[H]{};
        int f=-1;
        Z d=0;
        for(int trycol=0;trycol<l&&!d;trycol++){
            f=trycol;
            for(int i=0;i<l-1;i++){
                int sum=0;
                for(int j=0;j<l;j++){
                    sum+=chosen[i].v[j];
                    if(j!=f)mat[i][j-(j>f)]=sum;
                }
            }
            d=det(mat,l-1);
        }
        if(!d)return false;
        dd=abs(d);
        aa[f]=dd;bb[f]=0;
        Z sign=d<0?-1:1;
        for(int j=0;j<l;j++)if(j!=f){
            int c=j-(j>f);
            Vec saved{};
            for(int i=0;i<l-1;i++){
                saved[i]=mat[i][c];mat[i][c]=chosen[i].rhs;
            }
            bb[j]=sign*det(mat,l-1);
            for(int i=0;i<l-1;i++){
                mat[i][c]=0;
                for(int k=0;k<=f;k++)mat[i][c]-=chosen[i].v[k];
            }
            aa[j]=sign*det(mat,l-1);
            for(int i=0;i<l-1;i++)mat[i][c]=saved[i];
        }
        Z lo=0,ld=1,hi=old[0],hd=1;
        for(int j=0;j<l;j++){
            if(!aa[j]&&bb[j]<=0)return false;
            if(aa[j]>0 && lo*aa[j] < -bb[j]*ld){lo=-bb[j];ld=aa[j];}
            if(aa[j]<0 && -hi*aa[j] > bb[j]*hd){hi=bb[j];hd=-aa[j];}
        }
        if(lo*hd>=hi*ld)return false;
        for(int j=l-2;j>=0;j--){aa[j]+=aa[j+1];bb[j]+=bb[j+1];}
        return true;
    }
#else
    bool pencil(){
        Vec mat[H];
        for(int i=0;i<l-1;i++){
            int u=0;
            for(int j=0;j<l;j++)mat[i][j]=(u+=chosen[i].v[j]);
        }
        // Pivot on the rows in order. Column permutations track the gaps.
        int col[H];
        for(int i=0;i<l;i++){col[i]=i;mat[i][l]=i==l-1?0:chosen[i].rhs;}
        dd=1;
        for(int i=0;i<l-1;i++){
            int z=i;
            while(z<l && !mat[i][z])z++;
            if(z==l)return false;
            if(z!=i){
                swap(col[z],col[i]);
                for(int j=0;j<l-1;j++)swap(mat[j][z],mat[j][i]);
            }
            Z d=mat[i][i];
            for(int j=0;j<l-1;j++)if(j!=i){
                Z a=mat[j][i];
                for(int k=i+1;k<=l;k++)
                    {
                        Z numerator=mat[j][k]*d-a*mat[i][k];
                        assert(numerator%dd==0);
                        mat[j][k]=numerator/dd;
                    }
            }
            dd=d;
        }
        Z sign=dd<0?-1:1;
        dd*=sign;
        aa[col[l-1]]=dd;bb[col[l-1]]=0;
        Z lo=0,ld=1,hi=old[0],hd=1;
        for(int i=0;i<l-1;i++){
            Z a=aa[col[i]]=-mat[i][l-1]*sign;
            Z b=bb[col[i]]=mat[i][l]*sign;
            if(a>0 && -b*ld>a*lo){lo=-b;ld=a;}
            if(a<0 && b*hd< -a*hi){hi=b;hd=-a;}
            if(!a && b<=0)return false;
            if(hi*ld<=lo*hd)return false;
        }
        for(int i=l-2;i>=0;i--){aa[i]+=aa[i+1];bb[i]+=bb[i+1];}
        // Any prospective size is < the board, and is bounded above
        // by the greater of its affine endpoint values.
        Z lowCost=0,width=0;
        for(int j=0;j<l-1;j++)width=max(width,chosen[j].rhs);
        for(int i=0;i<l;i++){
            Z top,den;
            if(aa[i]>0){top=aa[i]*hi+bb[i]*hd;den=hd;}
            else{top=aa[i]*lo+bb[i]*ld;den=ld;}
            if(top<=0)return false;
            int m=1;
            for(int j=0;j<l-1;j++)m=max(m,chosen[j].v[i]);
            lowCost+=m*width*dd*den*1000/top;
        }
        return lowCost<=(K+1-int(old.size()))*1000;
    }
#endif
    void last(const Row& r,array<int,H> mx,Z maxWidth){
        numSystems++;
        Z a=0,b=r.rhs*dd;
        for(int i=0;i<l;i++){a+=aa[i]*r.v[i];b-=bb[i]*r.v[i];}
        if(!a || !b || (a<0)!=(b<0))return;
        if(a<0){a=-a;b=-b;}
        Z g=a;
        Vec x;
        Z prev=old[0]*a;
        Z areaLo=0,cost=0;
        for(int i=0;i<l;i++){
            Z v=aa[i]*b+bb[i]*a;
            if(v<=0||v>=prev*dd)return;
            assert(v%dd==0);x[i]=prev=v/dd;
            for(int j=1;j<int(old.size());j++)if(prev==a*old[j])return;
            int m=max(mx[i],1);
            areaLo+=m*prev*prev;
            cost+=m*maxWidth*a*1000/prev;
        }
        if(cost>1000*(K+1-int(old.size()))||areaLo>sq(old[0]*a))return;
        for(int i=0;i<l;i++)g=gcd(g,x[i]);
        Sizes s{old[0]*(a/g)};
        for(int i=0;i<l;i++)s.push_back(x[i]/g);
        for(int j=1;j<int(old.size());j++)s.push_back(old[j]*(a/g));
        numPos++;
        assert(a<=6*6*6*6*6 && s[0]<=100*6*6*6*6*6);
        for(int i=0;i<l;i++){
            const auto &u=i==l-1?r:chosen[i];
            Z z=0;for(int j=0;j<l;j++)z+=u.v[j]*s[j+1];
            assert(z*old[0]==s[0]*u.rhs);
        }
        if (s.size()>2) {
            Z big=0,second=0;
            for(int i=1;i<(int)s.size();i++)if(s[i]>big){second=big;big=s[i];}else second=max(second,s[i]);
            if (big+second>s[0])return;
            if(s.size()==6 && (4*big<=s[0]||9*second<=s[0]))return;
        }
        if(!investigated.insert(s).second)return;
        if(!area(s,1,sq(s[0]),K,0))return;
        numArea++;
        sort(s.begin()+1,s.end(),greater<Z>());
        if(s.size()>2 && s[1]+s[2]>s[0])return;
        answers.insert(s);
    }
    void search(int depth,int first,array<int,H> mx,Z width=0){
        if(depth==l-1 && !pencil())return;
        for(int h=first;h<(int)rows.size();h++){
            const Row& r=rows[h];
            if(depth==0 && r.total>3)break;
            array<int,H> updated=mx;int sum=0;
            for(int i=0;i<l;i++)sum+=max(1,updated[i]=max(updated[i],r.v[i]));
            if(sum>limit)continue;
            if(r.total==6 && sum>=11)continue;
            if(r.total==5 && sum>=13)continue;
            if(depth==l-1){last(r,updated,max(width,r.rhs));continue;}
            bool ok=true;
            for(int i=0;i<depth;i++)if(!compat(chosen[i],r,l)){ok=false;break;}
            if(!ok)continue;
            chosen[depth]=r;
            search(depth+1,h+1,updated,max(width,r.rhs));
        }
    }
    set<Sizes> run(){
        assert(old[0]<=100 && l>=1 && (int)old.size()+l<=6);
        oldArea.assign(old[0]*old[0]+1,100);oldArea[0]=0;
        for(int i=1;i<(int)old.size();i++){
            int t=old[i]*old[i];
            for(int j=t;j<(int)oldArea.size();j++)oldArea[j]=min(oldArea[j],oldArea[j-t]+1);
        }
        Row r;form(r,0,6);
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
int main(int argc,char**argv){
    static_assert(__cplusplus>=201703L);
    string prefix=argc>1?argv[1]:"catalog";
    vector<set<Sizes>> possible(6);
    possible[0].insert({1});
    for(int i=0;i<5;i++){
        cerr<<"stage "<<i<<" starts "<<possible[i].size()<<"\n";
        for(int j=1;i+j<=5;j++){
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
    for(int i=2;i<=5;i++){
        ofstream log(prefix+to_string(i)+".txt");
        for(const auto& row:possible[i]){for(auto v:row)log<<v<<" ";log<<"\n";}
        Profiles out;Sizes n(i+1);
        for(auto &s:possible[i]){
            assert(s[0]<=300);
            if(s[0]>=4*s[1]||s[0]>=9*s[2])continue;
            volume(s,n,1,K,cube(s[0]),out);
        }
        cerr<<i<<" sizes "<<out.size()<<" preliminary profiles\n";
        for(auto &[s,m]:out){
            cout<<s[0];for(int j=1;j<=i;j++)cout<<" "<<s[j]<<" "<<m[j];cout<<"\n";
        }
    }
}
