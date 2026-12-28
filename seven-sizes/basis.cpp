// Final batch check for the anchor with sides 1/2,1/4 at k=8.
// Every nonzero determinant under study is small. Use exhaustive integer rows.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>
#ifdef NDEBUG
#error Enable assertions
#endif
using namespace std;
using Row=array<int,5>;
using Mat=array<Row,5>;
int det(const Mat& A,int n){
    if(n==1)return A[0][0];
    int d=0;
    for(int j=0;j<n;++j)if(A[0][j]){
        Mat B{};
        for(int i=1;i<n;++i)for(int k=0;k<n;++k)if(k!=j)B[i-1][k-(k>j)]=A[i][k];
        d+=(j%2?-1:1)*A[0][j]*det(B,n-1);
    }
    return d;
}
int cube(int x){return x*x*x;}
int sum(const Row&v){return accumulate(v.begin(),v.end(),0);}
struct Calc{
    int e,T,low,weighted;
    vector<Row> possible;
    Mat V{},col{};
    int maxDet=0;
    map<int,int> tests,cyclic,area,line;
    bool rowbound(int M,int h)const{return h*h<=T && (M==h || cube(M-h)<(T-h*h)*(T-h*h));}
    void make(int i, int left,Row v){
        if(i==e){if(sum(v)>0)possible.push_back(v);return;}
        for(int a=0;a<=left;a++){v[i]=a;make(i+1,left-a,v);}
    }
    int check(int D,const Row&m){
        for(int r=0;r<e;r++){
            // D*g divides the weighted sum of squares for every adjugate column.
            int g=D,z=0;
            for(int j=0;j<e;j++){
                int a=col[r][j];
                g=gcd(g,2*m[j]*a);
                z+=m[j]*a*a;
            }
            if(z%(g*D))return 0;
        }
        Mat least{};
        for(auto&v:least)v.fill(100);
        for(auto&v:possible){
            if(!rowbound(sum(m),sum(v)))continue;
            bool ok=true;
            for(int j=0;j<e;j++)if(v[j]>m[j])ok=false;
            if(!ok)continue;
            for(int r=0;r<e;r++)if(inner_product(v.begin(),v.end(),col[r].begin(),0)%D)ok=false;
            if(ok)for(int i=0;i<e;i++)if(v[i])for(int j=0;j<e;j++)
                least[i][j]=min(least[i][j],v[j]);
        }
        for(int i=0;i<e;i++)for(int j=0;j<e;j++)if(least[i][j]){
            if(2*least[i][j]>m[j]+(i==j))return 1;
            if(i<j && 2*least[i][j]>=m[j])return 1;
        }
        return 2;
    }
    int stocks(int D,int i,Row m){
        if(cube(sum(m))>T*T)return -1;
        for(int j=0;j<e;j++)if(!rowbound(sum(m),sum(V[j])))return -1;
        if(i==e)return check(D,m);
        int score=-1;
        for(;cube(sum(m))<=T*T;m[i]++)
            score=max(score,stocks(D,i+1,m));
        return score;
    }
    void test(Row m){
        int D=abs(det(V,e));
        if(!D||D>weighted)return;
        for(int i=0;i<e;i++)for(int j=0;j<i;j++)
            if(inner_product(V[i].begin(),V[i].end(),V[j].begin(),0)==0 &&
                    sum(V[i])*sum(V[i])+sum(V[j])*sum(V[j])>T)return;
        maxDet=max(maxDet,D);
        if(D<=low)return;
        tests[D]++;
        int g=D;
        // Solve for each standard right side by column replacement.
        for(int r=0;r<e;r++)for(int j=0;j<e;j++){
            Mat A=V;
            for(int k=0;k<e;k++)A[k][j]=k==r;
            int a=col[r][j]=det(A,e);
            g=gcd(g,a);
        }
        if(g!=1)return;
        cyclic[D]++;
        int score=stocks(D,0,m);
        if(score>=1)area[D]++;
        if(score>=2)line[D]++;
    }
    void select(int depth,int start,Row m){
        if(depth==e){test(m);return;}
        for(int j=start;j<(int)possible.size();++j){
            if(!depth && sum(possible[j])>3)break;
            Row b=m;
            V[depth]=possible[j];
            for(int t=0;t<e;t++)b[t]=max(b[t],V[depth][t]);
            int M=sum(b);
            if(cube(M)>T*T)continue;
            bool ok=true;
            for(int k=0;k<=depth;k++)if(!rowbound(M,sum(V[k])))ok=false;
            if(ok)select(depth+1,j+1,b);
        }
    }
    void run(){
        int h=0;
        while((h+1)*(h+1)<=T)h++;
        make(0,h,{});
        sort(possible.begin(),possible.end(),[](auto& a,auto& b){return sum(a)<sum(b);});
        Row m{};
        for(int i=0;i<e;i++)m[i]=1;
        select(0,0,m);
        cout<<"e "<<e<<" T "<<T<<" max det "<<maxDet<<" cutoff "<<low<<"\n";
        assert(maxDet<=2*low);
        cout<<"det  matrices  primitive  area  lines\n";
        for(auto [d,t]:tests)cout<<d<<" "<<t<<" "<<cyclic[d]<<" "<<area[d]<<" "<<line[d]<<"\n";
    }
};
// e=5, T=36. Only two boxes need clipping by the half-space of row sum <=4.
struct Clip {
    Row b;
    Mat A{};
    vector<Row> vertices;
    int high=0;
    void vertex(int i,int inside,Row v){
        if(i==5){
            int h=sum(v);
            if(h && (inside==0 || h==4))vertices.push_back(v);
            return;
        }
        for(int a=0;a<=b[i] && sum(v)+a<=4;++a){
            int t=inside+(a && a<b[i]);
            if(t<=1){Row c=v;c[i]=a;vertex(i+1,t,c);}
        }
    }
    void visit(int i,int start){
        if(i==5){high=max(high,abs(det(A,5)));return;}
        for(int j=start;j+5-i<=int(vertices.size());++j){
            A[i]=vertices[j];visit(i+1,j+1);
        }
    }
    void run(){
        vertex(0,0,{});visit(0,0);
        cout<<"e 5 T 36 box";
        for(int a:b)cout<<" "<<a;
        cout<<" nonzero vertices "<<vertices.size()<<" max det "<<high<<"\n";
        assert(high<=108);
    }
};
int main(){
    Calc{2,33,6,16}.run();
    Calc{3,34,18,38}.run();
    Calc{4,35,36,76}.run();
    Clip{{3,2,2,2,1}}.run();
    Clip{{2,2,2,2,2}}.run();
}
