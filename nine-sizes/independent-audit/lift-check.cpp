// Use the prior independent transversal DP on the new bounded cases.
#include "lifting-core.inc"
int main(int argc,char**argv){
    assert(argc==3);
    for(string name:{"rare","nineL","short8"}){
        bool limits=name=="rare", smaller=name=="short8";
        ifstream data(limits?string(argv[1])+"/thirty.txt":string(argv[2])+"/rank.txt");
        ifstream rows(string(argv[1])+"/"+name+".txt");
        assert(data && rows);
        Batch b; int count=0,retained=0;
        while(data>>b.m>>b.f){
            if(limits){int flag,visits; assert(data>>flag>>visits);retained+=flag;}
            assert(b.m<=10);
            for(int i=0;i<b.m;i++)assert(data>>b.residue[i]);
            if(!limits && (smaller ? b.m!=8 || b.f!=2 : b.m!=9 || b.f<3 || b.f>5))continue;
            count++;sort(b.residue,b.residue+b.m);
            for(b.c=1;b.c<=(smaller?15:12);b.c++){
                b.R=b.c*b.f;
                b.T=b.c<=12?30:29;
                b.search(b.m,b.R*b.R,0);
            }
        }
        vector<Row> expected;string s;
        while(getline(rows,s)){
            istringstream in(s);int x;assert(in>>x && x==0);
            Row v;while(in>>x)v.push_back(x);
            expected.push_back(v);
        }
        sort(b.found.begin(),b.found.end());sort(expected.begin(),expected.end());
        cout<<name<<" families "<<count<<" including budget retentions "<<retained<<" lifts "<<b.found.size()<<endl;
        assert(count==(limits?14:smaller?1:63) && retained==(limits?2:0));
        assert(b.found==expected);
    }
}
