// Independent exhaustive audit. C++17, one thread. Input: width, color
// count, mode (orbit/all/single), then n strings with digits as colors.
// stdout lists all unrestricted-row subsets of the requested cardinality.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

using namespace std;
constexpr int W=21, WORDS=252;
using Domain=bitset<WORDS>;
struct RowWord {
    string value;
    array<uint32_t,3> masks{};
    explicit RowWord(string s):value(std::move(s)) {
        for (unsigned y=0;y<value.size();++y) masks.at(value[y]-'0') |= 1u<<y;
    }
};
int n,colors;
vector<RowWord> dictionary[W];
vector<Domain> neighbor[W][W];
vector<array<int,3>> edges;
array<int,W> chosen;
unsigned long long leaves=0, visits=0, cnodes=0;
vector<unsigned> found;

void make_dictionary(int row,const string &s,const string &mode) {
    set<string> words;
    if(mode=="single")words.insert(s);
    else if(mode=="all"){
        int count=1;
        for(int y=0;y<n;++y) count*=colors;
        for(int t=0;t<count;++t){
            int q=t; string w=s;
            for(char &v:w){v='0'+q%colors;q/=colors;}
            words.insert(w);
        }
    } else if(mode=="orbit"){
        string pi="012";
        do{
            for(int sign:{-1,1})for(int start=0;start<n;++start){
                string w;
                for(int y=0;y<n;++y) w+=pi[s[(start+sign*y+n)%n]-'0'];
                words.insert(w);
            }
        }while(next_permutation(pi.begin(),pi.end()));
    } else throw runtime_error("mode");
    if(words.size()>WORDS)throw runtime_error("capacity");
    for(auto w:words)dictionary[row].emplace_back(w);
}

void compatibility() {
    for(int top=0;top<n;++top)for(int bottom=top+1;bottom<n;++bottom){
        const int gap=bottom-top;
        auto &T=dictionary[top], &B=dictionary[bottom];
        neighbor[top][bottom].resize(T.size());
        neighbor[bottom][top].resize(B.size());
        for(unsigned b=0;b<B.size();++b){
            array<uint32_t,3> pairs{};
            for(int c=0;c<colors;++c)pairs[c]=B[b].masks[c] & (B[b].masks[c]>>gap);
            for(unsigned a=0;a<T.size();++a){
                bool ok=true;
                for(int c=0;c<colors;++c)if(T[a].masks[c]&pairs[c])ok=false;
                if(ok){neighbor[top][bottom][a].set(b);neighbor[bottom][top][b].set(a);}
            }
        }
    }
    for(int middle=0;middle<n*n;++middle){
        int x=middle/n,y=middle%n;
        for(int h=1;h<=x&&y+h<n;++h)edges.push_back({middle-h*n,middle,middle+h});
    }
}

bool cells(vector<unsigned> dom,const vector<unsigned>& relevant) {
    ++cnodes;
    // A singleton pair forces a deletion at the third vertex of its physical L.
    bool changed=true;
    while(changed){
        changed=false;
        for(auto index:relevant){
            const auto& l=edges[index];
            for(int k=0;k<3;++k){
                unsigned a=dom[l[(k+1)%3]],b=dom[l[(k+2)%3]];
                if((a&(a-1))||a!=b||!(dom[l[k]]&a))continue;
                dom[l[k]] &= ~a;
                if(!dom[l[k]])return false;
                changed=true;
            }
        }
    }
    int at=-1;
    for(int p=(int)dom.size()-1;p>=0;--p){
        if(__builtin_popcount(dom[p])<=1)continue;
        if(at<0||__builtin_popcount(dom[p])<__builtin_popcount(dom[at]))at=p;
    }
    if(at<0){found=dom;return true;}
    for(int c=colors-1;c>=0;--c)if(dom[at]&(1u<<c)){
        auto next=dom;next[at]=1u<<c;
        if(cells(next,relevant))return true;
    }
    return false;
}

bool search(array<Domain,W> dom,unsigned todo,unsigned released,const vector<unsigned>& relevant){
    ++visits;
    if(!todo){
        ++leaves;
        vector<unsigned> physical(n*n,(1u<<colors)-1);
        for(int x=0;x<n;++x)if(!(released&(1u<<x))){
            const auto &w=dictionary[x].at(chosen[x]).value;
            for(int y=0;y<n;++y)physical[x*n+y]=1u<<(w[y]-'0');
        }
        return cells(physical,relevant);
    }
    int row=-1;
    for(int x=n-1;x>=0;--x)if((todo&(1u<<x))&&(row<0||dom[x].count()<dom[row].count()))row=x;
    todo ^= 1u<<row;
    for(int i=(int)dictionary[row].size()-1;i>=0;--i)if(dom[row][i]){
        auto next=dom;bool ok=true;
        for(int x=0;x<n;++x)if(todo&(1u<<x)){
            next[x]&=neighbor[row][x][i];
            if(next[x].none()){ok=false;break;}
        }
        if(ok){
            chosen[row]=i;
            if(search(next,todo,released,relevant))return true;
        }
    }
    return false;
}
int main(int argc,char**argv){
    if(argc<2)return 2;
    int k=stoi(argv[1]);int lo=argc>2?stoi(argv[2]):0;int hi=argc>3?stoi(argv[3]):2147483647;
    string mode;cin>>n>>colors>>mode;
    if(n<1||n>W||colors<1||colors>3||k<0||k>=n)throw runtime_error("input range");
    for(int x=0;x<n;++x){string s;cin>>s;if((int)s.size()!=n)throw runtime_error("bad row");make_dictionary(x,s,mode);}
    compatibility();
    int ordinal=0;
    for(unsigned released=0;released<(1u<<n);++released){
        if(__builtin_popcount(released)!=k)continue;
        if(ordinal++<lo)continue;
        if(ordinal>hi)break;
        array<Domain,W> dom{};unsigned todo=((1u<<n)-1)^released;
        // All words on every unreleased row are allowed. No palette symmetry is fixed.
        for(int x=0;x<n;++x)for(unsigned i=0;i<dictionary[x].size();++i)dom[x].set(i);
        vector<unsigned> relevant;
        for(unsigned e=0;e<edges.size();++e){
            auto l=edges[e]; if(released & ((1u<<(l[0]/n))|(1u<<(l[1]/n))))relevant.push_back(e);
        }
        visits=leaves=cnodes=0;
        bool sat=search(dom,todo,released,relevant);
        cout<<released<<" "<<(sat?"FOUND":"EXHAUSTED")<<" "<<visits<<" "<<leaves<<" "<<cnodes<<"\n";
        if(sat){for(int x=0;x<n;++x){cout<<"# ";for(int y=0;y<n;++y)cout<<__builtin_ctz(found[x*n+y]);cout<<"\n";}}
    }
    return 0;
}
