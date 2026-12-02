// Complete search by branching on the union of two violated triples.
#include <algorithm>
#include <array>
#include <iostream>
#include <set>
#include <stdexcept>
#include <vector>
using namespace std;
using Triple = array<int,3>;
struct Check {
    int n, original, limit;
    long long nodes=0, maxnodes;
    vector<int> board, used;
    vector<Triple> L;
    set<int> bad;
    vector<vector<int>> incident;
    Check(int side, vector<int> g, int r, long long cap):
        n(side), limit(r), maxnodes(cap), board(g),used(n*n),incident(n*n) {
        for(int row=0;row<n;row++) for(int col=0;col<n;col++)
            for(int end=row+1;end<n && col+end-row<n;end++){
                Triple t={row*n+col,end*n+col,end*n+col+end-row};
                int e=L.size(); L.push_back(t);
                for(int p:t)incident[p].push_back(e);
                if(mono(e))bad.insert(e);
            }
        if(bad.empty()) throw invalid_argument("expected improper input");
        original=bad.size()==1?*bad.begin():-1;
    }
    bool mono(int e) {
        auto [p,q,r]=L[e]; return board[p]==board[q] && board[q]==board[r];
    }
    void set_color(int p,int value){
        board[p]=value;
        for(auto e:incident[p]){
            if(mono(e))bad.insert(e);else bad.erase(e);
        }
    }
    bool dfs(int depth){
        if(++nodes>maxnodes)throw overflow_error("cap");
        if(bad.size()<=1 && !bad.count(original))return true;
        if(depth==limit)return false;
        vector<int> edges(bad.begin(),bad.end());
        auto available=[&](int e){
            return count_if(L[e].begin(),L[e].end(),[&](int p){return !used[p];});
        };
        sort(edges.begin(),edges.end(),[&](int a,int b){
            auto pa=make_pair(available(a),a),pb=make_pair(available(b),b);
            return pa<pb;
        });
        // From disjoint available vertex sets, at most one edge may survive.
        vector<bool> occupied(n*n);
        int disjoint=0;
        for(int e:edges){
            bool overlaps=false;
            for(int p:L[e]) if(!used[p] && occupied[p])overlaps=true;
            if(overlaps)continue;
            ++disjoint;
            for(int p:L[e]) if(!used[p])occupied[p]=true;
        }
        if(disjoint>limit-depth+1)return false;
        set<int> choices;
        auto collect=[&](int e){for(int p:L[e])if(!used[p])choices.insert(p);};
        if(bad.count(original))collect(original);
        else {collect(edges.at(0));collect(edges.at(1));}
        vector<int> blocked;
        for(int p:choices){
            // Child paths partition by first edited candidate; earlier choices
            // must stay unchanged. Restore them all after the sibling list.
            used[p]=1;
            int old=board[p];
            for(int k=1;k<3;k++){
                set_color(p,(old+k)%3);
                if(dfs(depth+1))return true;
            }
            set_color(p,old);blocked.push_back(p);
        }
        for(int p:blocked)used[p]=0;
        return false;
    }
};
int main(int argc,char**argv){
    if(argc!=3)return 2;
    int n; if(!(cin>>n)||n<2 ||n>100)return 2;
    vector<int> board(n*n);
    for(int&x:board)if(!(cin>>x)||x<0||x>2)return 2;
    Check test(n,board,stoi(argv[1]),stoll(argv[2]));
    try {
        bool ok=test.dfs(0);
        cout<<(ok?"WITNESS":"EXHAUSTED")<<" "<<test.nodes<<"\n";
        if(ok) for(int i=0;i<n*n;i++)cout<<test.board[i]<<(i%n==n-1?'\n':' ');
    } catch(const overflow_error&){cout<<"CUTOFF "<<test.nodes<<"\n";}
}
