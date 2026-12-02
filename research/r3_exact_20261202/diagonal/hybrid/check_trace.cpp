// Independently rebuild quotient constraints from physical coordinates, replay proof.
#include <algorithm>
#include <array>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <vector>
using namespace std;

int input() {
    int n;
    if (!(cin >> n)) throw runtime_error("unexpected end of stream");
    return n;
}
struct Verifier {
    vector<vector<int>> incident, rules;
    int count = 0, nodes = 0;
    Verifier(const vector<int>& seed, const set<int>& mask) {
        vector<int> id;
        map<pair<int,int>,int> blocks;
        for(int p=0;p<441;p++) {
            int line=p/21-p%21;
            // Nonnegative second component denotes a tied seed color. Negative
            // values identify singleton cells on released lines.
            pair<int,int> key={line, mask.count(line)?-1-p:seed[p]};
            auto result=blocks.emplace(key,count);
            if(result.second)++count;
            id.push_back(result.first->second);
        }
        incident.resize(count);
        set<vector<int>> distinct;
        for(int elbow=0;elbow<441;elbow++) {
            for(int d=1;d<=elbow/21 && d+elbow%21<21;d++) {
                set<int> indexed={id[elbow-21*d],id[elbow],id[elbow+d]};
                distinct.emplace(indexed.begin(),indexed.end());
            }
        }
        for(auto& r:distinct){
            for(int i:r)incident[i].push_back((int)rules.size());
            rules.push_back(r);
        }
    }
    bool conflict(vector<int>& dom,vector<int> work) {
        while(!work.empty()) {
            auto &r=rules[work.back()];work.pop_back();
            // A singleton domain is forced. Forbid a color only when all other
            // members of a rule are already forced to that color.
            for(int c:{1,2,4}){
                int possible=-1;bool applicable=true;
                for(int v:r) {
                    if(!(c&dom[v])){applicable=false;break;}
                    if(dom[v]!=c) {
                        if(possible>=0){applicable=false;break;}
                        possible=v;
                    }
                }
                if(!applicable)continue;
                if(possible<0)return true;
                dom[possible]-=c;
                work.insert(work.end(),incident[possible].begin(),incident[possible].end());
            }
        }
        return false;
    }
    void replay(vector<int> dom,const vector<int>& pending){
        ++nodes;
        int branch=input();
        if(conflict(dom,pending)) {
            if(branch!=-1)throw runtime_error("must close conflict leaf");
            return;
        }
        if(branch<0||branch>=count||__builtin_popcount(dom[branch])<2)
            throw runtime_error("invalid branch or unjustified conflict");
        int left=dom[branch], n=input();
        if(n!=__builtin_popcount(left))throw runtime_error("incomplete children");
        for(int i=0;i<n;i++){
            int c=input();
            if(!(c==1||c==2||c==4)||!(left&c))throw runtime_error("invalid branch color");
            left-=c;
            auto child=dom;child[branch]=c;
            replay(child,incident[branch]);
        }
        if(left)throw runtime_error("missing branch");
    }
};
int main(){
    vector<int> s;
    for(int i=0;i<441;i++){int c=input();if(c<0||c>2)throw runtime_error("palette");s.push_back(c);}
    int k;
    while(cin>>k){
        set<int> mask;
        for(int i=0;i<k;i++){int d=input();if(d< -20||d>20||!mask.insert(d).second)throw runtime_error("mask");}
        int claimed=input();
        Verifier v(s,mask);
        vector<int> todo;
        for(int i=0;i<(int)v.rules.size();i++)todo.push_back(i);
        v.replay(vector<int>(v.count,7),todo);
        if(v.nodes!=claimed)throw runtime_error("node count mismatch");
        cout<<v.nodes<<"\n";
    }
}
