// Finite extension by a planar section with at most thirteen new squares.
#include <algorithm>
#include <array>
#include <sstream>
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
#ifdef EIGHT_AUX
static constexpr int H=9;
#else
static constexpr int H=8;
#endif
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
int K=47;
int target=6;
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
struct Anchor{
    Sizes base;
    Z cross=100000;
    vector<Sizes> list;
    int lower=47;
    void append(const Sizes& n,Z area){
        cross=min(cross,area);
        int k=accumulate(n.begin()+1,n.end(),0);
        lower=min(lower,k);
        // Keep only componentwise minimal lower bounds, independently of area.
        for(auto&v:list){bool sub=true;for(int j=1;j<n.size();j++)if(v[j]>n[j])sub=false;if(sub)return;}
        list.push_back(n);
    }
    bool fits(const Sizes& s,const Sizes& lowerBounds)const{
        Z q=s[0],fac=q/base[0];
        assert(q%base[0]==0);
        for(auto&u:list){
            Z vol=0;int cnt=0;bool ok=true;
            int k=1;
            for(int j=1;j<s.size();j++){
                Z m=lowerBounds[j];
                if(k<base.size() && s[j]==fac*base[k]){m=u[k];++k;}
                cnt+=m;vol+=m*cube(s[j]);
                if(cnt>cube(q/s[j])){ok=false;break;}
            }
            if(ok&&vol<=cube(q)&&cnt<=K)return true;
        }
        return false;
    }
};
map<Sizes,Anchor> loadAnchors(){
    ifstream f("tri.txt");assert(f.good());
    map<Sizes,Anchor> out;
    string line;
    while(getline(f,line)){
        stringstream in(line);
        Z q,c,a,b;in>>q>>c;
        Sizes key{q},n{0};
        while(in>>a>>b){key.push_back(a);n.push_back(b);}
        out[key].base=key;out[key].append(n,c);
    }
    return out;
}
using States=map<Sizes,Sizes>;
void join(States& all,const Sizes& s,const Sizes& n){
    auto [it,ok]=all.emplace(s,n);
    if(!ok)for(int j=1;j<n.size();j++)it->second[j]=min(n[j],it->second[j]);
}
struct Extend {
    Anchor& anchor;
    Sizes need;
    Sizes old;
    int l,limit,T,oldMin;
    int tailCost[7][14]{};
    void prepare(){
        int q=old[0];
        int f=q/anchor.base[0];
        minArea=anchor.cross*f*f;
        set<Z> good;
        for(int i=1;i<anchor.base.size();i++)for(Z r:left)if(r>anchor.base[i]*f)good.insert(r-anchor.base[i]*f);
        left.swap(good);
        int k=1;
        oldMin=anchor.lower;
        for(int i=1;i<old.size();i++){
            if(k<anchor.base.size()&&old[i]==anchor.base[k]*f)++k;
            else oldMin+=need[i];
        }
        assert(k==anchor.base.size());
        T=K-oldMin;
        if(T<=0)return;
        limit=maxSquare(T);
        for(int h=1;h<=6;h++)for(int m=h;m<=13;m++){
            int z=0;while(z*z<(m-h)*(m-h)*(m-h))z++;
            tailCost[h][m]=z;
        }
    }
    set<Z> left;
    vector<Row> rows;
    Row chosen[H];
    States answers;
    set<Sizes> investigated;
    Extend(const Sizes& a,int ell,Anchor& z,const Sizes& n): anchor(z),need(n),old(a),l(ell),limit(13),left(residues(a)){}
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
    // Old square areas are bounded integer coins. See the accompanying note.
    vector<int> oldArea;
    int planeCount[H+1]{};
    Z minArea=0;
    bool projections(const Sizes& S, Z A, Z energy){
        // Each nonempty projected row must have a positive old complement.
        // T bounds P*W. energy is a lower bound for 1000*W.
        Z q=S[0],factor=q/old[0];
        Z cap=min(q-1,1000*q*T/energy);
        if(A>cap*cap)return false; // both projections <= cap
        if(l==1){
            Z a=S[1],cnt=planeCount[1];
            for(int j=1;j*j<=cnt;j++){
                if(j*a>cap)break;
                if((j*a)%factor==0 && left.count(j*a/factor))return true;
            }
            return false;
        }
        // Every pair of perpendicular lines meeting in a fresh square
        // uses two disjoint sets of other fresh squares.
        int r[H+1]{};
        int mx[H+1]{};
        int mn[H+1][H+1];
        for(int i=1;i<=l;i++)for(int j=1;j<=l;j++)mn[i][j]=100;
        Z high=0;
        auto work=[&](auto&&self,int i,Z w,int count)->void{
            if(i==l+1){
                if(!w||w%factor || !left.count(w/factor))return;
                high=max(high,w);
                for(int j=1;j<=l;j++)if(r[j]){
                    mx[j]=max(mx[j],r[j]);
                    for(int t=1;t<=l;t++)mn[j][t]=min(mn[j][t],r[t]);
                }
                return;
            }
            int u=min<Z>(planeCount[i],(cap-w)/S[i]);
            for(int n=0;n<=u&&(n+count)*(n+count)<=T;n++){
                r[i]=n;self(self,i+1,w+n*S[i],count+n);
            }
        };
        work(work,1,0,0);
        if(A>high*cap)return false;
        for(int i=1;i<=l;i++){
            if(!mx[i]||S[i]*planeCount[i]>mx[i]*cap)return false;
            for(int j=1;j<=l;j++){
                if(2*mn[i][j]>planeCount[j]+(i==j))return false;
                if(mn[i][j]*S[i]*planeCount[i]>mx[i]*S[j]*planeCount[j])return false;
                if(i!=j && 2*mn[i][j]*S[i]>planeCount[j]*min(S[i],S[j]))return false;
            }
        }
        return true;
    }
    bool area(const Sizes& S,int i,Z rem,int free,int count,Z energy=0){
        if(i==l+1){
            Z f=S[0]/old[0];
            if(rem%(f*f)||oldArea[rem/(f*f)]>free) return false;
            Z A=S[0]*S[0]-rem;
            
            if(Wide(A)*energy*energy>sq(Wide(S[0])*T*1000))return false;
            if(rem<minArea*f*f) return false;
            return projections(S,A,energy);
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
        return lowCost<=T*1000;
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
        if(cost>1000*T||areaLo>sq(old[0]*a))return;
        for(int i=0;i<l;i++)g=gcd(g,x[i]);
        Sizes s{old[0]*(a/g)};
        for(int i=0;i<l;i++)s.push_back(x[i]/g);
        for(int j=1;j<int(old.size());j++)s.push_back(old[j]*(a/g));
        numPos++;
        assert(a<=46656 && s[0]<=100000);
        for(int i=0;i<l;i++){
            const auto &u=i==l-1?r:chosen[i];
            Z z=0;for(int j=0;j<l;j++)z+=u.v[j]*s[j+1];
            assert(z*old[0]==s[0]*u.rhs);
        }
        if (s.size()>2) {
            Z big=0,second=0;
            for(int i=1;i<(int)s.size();i++)if(s[i]>big){second=big;big=s[i];}else second=max(second,s[i]);
            if (big+second>s[0])return;
            if(s.size()==target+1 && (4*big<=s[0]||9*second<=s[0]))return;
        }
        if(!investigated.insert(s).second)return;
        Sizes z=s;
        sort(z.begin()+1,z.end(),greater<Z>());
        Sizes lower(z.size(),1);lower[0]=0;
        Z factor=s[0]/old[0];
        int k=1;
        for(int j=1;j<z.size();j++){
            if(k<old.size()&&z[j]==factor*old[k])lower[j]=need[k++];
            else if(l==1)lower[j]=sq(factor);
        }
        assert(k==old.size());
        if(!anchor.fits(z,lower))return;
        if(!area(s,1,sq(s[0]),K,0))return;
        numArea++;
        join(answers,z,lower);
    }
    void search(int depth,int first,array<int,H> mx,Z width=0){
        if(depth==l-1 && !pencil())return;
        for(int h=first;h<(int)rows.size();h++){
            const Row& r=rows[h];
            if(depth==0 && r.total>3)break;
            array<int,H> updated=mx;int sum=0;
            for(int i=0;i<l;i++)sum+=max(1,updated[i]=max(updated[i],r.v[i]));
            if(sum>limit)continue;
            int y=r.total;
            if(y*y+tailCost[y][sum]>T)continue;
            if(y*y*max(width,r.rhs)>T*r.rhs)continue;
            if(depth==l-1){last(r,updated,max(width,r.rhs));continue;}
            bool ok=true;
            for(int i=0;i<depth;i++)if(!compat(chosen[i],r,l)){ok=false;break;}
            if(!ok)continue;
            chosen[depth]=r;
            search(depth+1,h+1,updated,max(width,r.rhs));
        }
    }
    States run(){
        assert(old[0]<=1620 && l>=1 && (int)old.size()+l<=H);
        oldArea.assign(old[0]*old[0]+1,100);oldArea[0]=0;
        for(int i=1;i<(int)old.size();i++){
            int t=old[i]*old[i];
            int lim=min<Z>(47,sq(old[0]/old[i]));
            for(int k=1;lim;k*=2){
                int use=min(lim,k);lim-=use;
                for(int j=oldArea.size()-1;j>=t*use;j--)oldArea[j]=min(oldArea[j],oldArea[j-t*use]+use);
            }
        }
        prepare();
        if(T<=0 || limit<l)return {};
        left.erase(old[0]);
        int cap=1;while(sq(cap+1)<=T)cap++;
        Row r;form(r,0,cap);
        sort(rows.begin(),rows.end(),[](auto &a,auto &b){return a.total<b.total;});
        search(0,0,{});
        return move(answers);
    }
};
struct Candidates{
    Sizes sides,limit,multiplicities;
    int r;
    Z q;
    set<Sizes> profiles;
    Z total=0;
    Candidates(const Sizes&s):sides(s),limit(s.size()),multiplicities(s.size()),r(s.size()-1),q(s[0]){}
    void volume(int i,int left,Z rest){
        Z x=sides[i];
        if(i==r-1){
            Z y=sides[r],num=rest-left*cube(y),den=cube(x)-cube(y);
            if(num<=0||num%den)return;
            Z a=num/den, b=left-a;
            if(a<limit[i]||b<limit[r]||K-b>cube(q/x)||K>cube(q/y))return;
            multiplicities[i]=a;multiplicities[r]=b; Z area=0;
            for(int j=1;j<=r;j++)area+=multiplicities[j]*sq(sides[j]);
            if(area<2*q*q)return;
            Z checkVol=0;
            for(int j=1;j<=r;j++)checkVol+=multiplicities[j]*cube(sides[j]);
            assert(checkVol==cube(q) && accumulate(multiplicities.begin(),multiplicities.end(),Z(0))==K);
            total++;
            Sizes v{q};
            for(int j=1;j<=r;j++){v.push_back(sides[j]);v.push_back(multiplicities[j]);}
            profiles.insert(v);return;
        }
        int leftMin=0;Z minVol=0;
        for(int j=i+1;j<=r;j++){leftMin+=limit[j];minVol+=limit[j]*cube(sides[j]);}
        int hi=min<Z>({left-leftMin,cube(q/x)-K+left,rest/cube(x)});
        for(int count=limit[i];count<=hi;count++){
            Z next=rest-count*cube(x)-minVol;
            if(next>(left-count-leftMin)*cube(sides[i+1]))continue;
            if(next<(left-count-leftMin)*cube(sides[r]))break;
            multiplicities[i]=count;
            volume(i+1,left-count,next+minVol);
        }
    }
    void run(const Anchor&A,const Sizes& lower){
        if(4*sides[1]<=q||9*sides[2]<=q)return;
        Z f=q/A.base[0];
        for(auto& requirements:A.list){
            limit=lower;
            int k=1;
            for(int i=1;i<=r;i++){
                if(k<A.base.size()&&sides[i]==A.base[k]*f)limit[i]=requirements[k++];
            }
            assert(k==A.base.size());
            volume(1,K,cube(q));
        }
    }
};
int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    auto data=loadAnchors();set<Sizes> results;
    assert(argc>=3);K=atoi(argv[1]);target=atoi(argv[2]);
    #ifdef EIGHT_AUX
    assert(K==28 && target==8);
#else
    assert(K>=20&&K<=47 && target>=2 && target<=7);
#endif
    int index=0;
    vector<int64_t> count(H),qmax(H);
    for(auto&[base,A]:data){
        ++index;
        if(K==47 && target==7 && base.size()==2)continue;
        if(argc>3 && index<atoi(argv[3]))continue;
        if(argc>4 && index>atoi(argv[4]))continue;
        int offset=base.size()-1;if(offset>target||A.lower+target-offset>K)continue;
        cerr<<"anchor "<<index<<" (";for(auto a:base)cerr<<a<<",";cerr<<") count "<<A.lower;
        vector<States> layers(target+1);
        Sizes initial(base.size(),1);initial[0]=0;
        layers[offset].emplace(base,initial);
        numSystems=numPos=numArea=0;
        for(int i=offset;i<=target;i++){
            int top=layers[i].empty()?0:layers[i].rbegin()->first[0];
            qmax[i]=max<Z>(qmax[i],top);
            count[i]+=layers[i].size();
            cerr<<" "<<i<<"="<<layers[i].size()<<"/"<<top;
            for(auto&[s,n]:layers[i]){
                if(i==target){
                    Candidates c(s);c.run(A,n);
                    results.insert(c.profiles.begin(),c.profiles.end());
                    continue;
                }
                for(int j=1;i+j<=target;j++){
                    auto more=Extend(s,j,A,n).run();
                    for(auto&[z,lower]:more)join(layers[i+j],z,lower);
                }
            }
        }
        cerr<<" tries "<<numSystems<<" pos "<<numPos<<" area "<<numArea<<" cumulative profiles "<<results.size()<<"\n";
    }
    for(auto& v:results){for(int i=0;i<v.size();i++)cout<<(i?" ":"")<<v[i];cout<<"\n";}
    cerr<<"profiles "<<results.size()<<" maxq "<<(results.empty()?0:results.rbegin()->at(0))<<"\n";
    for(int i=1;i<=target;i++)cerr<<i<<" "<<count[i]<<" maxq "<<qmax[i]<<"\n";
}
