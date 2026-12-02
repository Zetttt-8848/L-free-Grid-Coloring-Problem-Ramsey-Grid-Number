// Exhaust all proper repairs within a bounded Hamming ball of a supplied square.
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <vector>
#include <stdexcept>
#include <algorithm>
using namespace std;
struct Search {
    using L=array<int,3>;
    int n,budget;
    vector<L> edges;
    vector<vector<int>> incident;
    vector<int> board, locked, conflicts;
    vector<int> slots; // -1 for a satisfied edge, otherwise its conflict-list index
    int64_t visited=0,cap;
    bool bad(int i){
        const L& e=edges[i];
        return board[e[0]]==board[e[1]] && board[e[0]]==board[e[2]];
    }
    void update(int i){
        if(bad(i)){
            if(slots[i]<0){slots[i]=conflicts.size();conflicts.push_back(i);}
        }else if(slots[i]>=0){
            int last=conflicts.back();
            conflicts[slots[i]]=last;slots[last]=slots[i];
            conflicts.pop_back();slots[i]=-1;
        }
    }
    void assign(int p,int v){
        board[p]=v;
        for(int i:incident[p])update(i);
    }
    Search(int n,int budget,int64_t cap,vector<int> input):
        n(n),budget(budget),incident(n*n),board(input),locked(n*n),cap(cap){
        for(int y=0;y<n;y++)for(int v=0;v<n;v++)for(int x=0;x<v;x++){
            if(y+v-x>=n)continue;
            L e={x*n+y,v*n+y,v*n+(y+v-x)};
            for(int p:e)incident[p].push_back(edges.size());
            slots.push_back(-1);edges.push_back(e);update(edges.size()-1);
        }
    }
    bool solve(int remain){
        ++visited;if(visited>cap)throw overflow_error("cap");
        if(conflicts.empty())return true;
        if(remain==0)return false;
        // Every conflict needs a hit. Bounds are applied to the most constrained
        // rows first; lexicographic physical edge order is deterministic.
        int best=-1,score=-1;
        vector<int> hits(n*n);
        for(int i:conflicts)for(int p:edges[i])if(!locked[p])++hits[p];
        vector<pair<int,int>> ordered;
        for(int i:conflicts){
            int free=0,freq=0;
            for(int p:edges[i])if(!locked[p]){++free;freq+=hits[p];}
            if(!free)return false;
            int rank=10000*(3-free)+300-freq;
            if(best<0 || rank>score || (rank==score && i<best)){score=rank;best=i;}
            ordered.emplace_back(-rank,i);
        }
        sort(ordered.begin(),ordered.end());
        vector<bool> taken(n*n);
        int needed=0;
        for(auto [rank,i]:ordered){
            bool covered=false;
            for(int p:edges[i])if(!locked[p] && taken[p])covered=true;
            if(!covered){
                if(++needed>remain)return false;
                for(int p:edges[i])if(!locked[p])taken[p]=true;
            }
        }
        vector<int> fixed;
        for(int p:edges[best])if(!locked[p]){
            int old=board[p];locked[p]=1;fixed.push_back(p);
            for(int v=0;v<3;v++)if(v!=old){
                assign(p,v);
                if(solve(remain-1))return true;
            }
            assign(p,old);
        }
        for(int p:fixed)locked[p]=0;
        return false;
    }
};
int main(int argc,char** argv){
    if(argc!=3 && argc!=4)return 2;int n;cin>>n;
    if(n<2 || n>100)return 2;
    vector<int> g(n*n);
    for(int&p:g)if(!(cin>>p)||p<0||p>2)return 2;
    Search s(n,stoi(argv[1]),stoll(argv[2]),g);
    try{
        bool positive;
        if(argc==4){
            int shard=stoi(argv[3]);
            if(shard<0 || shard>=6 || s.budget<=0 || s.conflicts.size()!=1)return 2;
            auto edge=s.edges[s.conflicts.front()];
            int first=shard/2;
            for(int i=0;i<=first;i++)s.locked[edge[i]]=1;
            int p=edge[first],old=s.board[p];
            s.assign(p,(old+1+shard%2)%3);
            positive=s.solve(s.budget-1);
        }else positive=s.solve(s.budget);
        cout<<(positive?"WITNESS":"EXHAUSTED")<<" "<<s.visited<<"\n";
        if(positive)for(int i=0;i<n*n;i++)cout<<s.board[i]<<(i%n==n-1?'\n':' ');
    }catch(const overflow_error& e){cout<<"CUTOFF "<<s.visited<<"\n";}
}
