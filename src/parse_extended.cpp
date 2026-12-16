// Independent Lichess PGN stream reducer. No player IDs in results.
#include <algorithm>
#include <array>
#include <cctype>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <tuple>
#include <set>
using namespace std;
using ll=long long;
int floorbin(int x,int w){return x>=0?x/w*w:-((-x+w-1)/w)*w;}
string lower(string s){for(char &c:s)c=tolower((unsigned char)c);return s;}
int rating(const string& s){try{size_t n;int r=stoi(s,&n);return n==s.size()&&r>0&&r<10000?r:-1;}catch(...){return -1;}}
struct Game{
 string event,white,black,wr,br,tc,result,term,lastsan;
 int plies=0,depth=0; bool comment=false,ended=false;
 void moves(const string& line){
  string tok;
  auto flush=[&](){
   if(tok.empty())return;
   if(tok=="1-0"||tok=="0-1"||tok=="1/2-1/2"||tok=="*"){ended=true;tok.clear();return;}
   size_t i=0;while(i<tok.size()&&(isdigit((unsigned char)tok[i])||tok[i]=='.'))++i;
   // A result token is handled above; support SAN attached to move numbers.
   if(i<tok.size()&&!ended&&tok[i]!='$'&&tok[i]!='!'&&tok[i]!='?'&&tok[i]!='%'){++plies;lastsan=tok.substr(i);}
   tok.clear();
  };
  for(char c:line){
   if(comment){if(c=='}')comment=false;continue;}
   if(c=='{'){flush();comment=true;continue;}
   if(c=='('){flush();++depth;continue;}
   if(c==')'){flush();if(depth>0)--depth;continue;}
   if(depth)continue;
   if(c==';'){flush();break;}
   if(isspace((unsigned char)c)){flush();continue;}
   tok+=c;
  }flush();
 }
 void tag(const string& l){
  auto sp=l.find(' '),q=l.find('"'),r=l.rfind('"');
  if(sp==string::npos||q==string::npos||r<=q)return;
  string k=l.substr(1,sp-1),v=l.substr(q+1,r-q-1);
  if(k=="Event")event=v;else if(k=="WhiteTitle")white=v;else if(k=="BlackTitle")black=v;
  else if(k=="WhiteElo")wr=v;else if(k=="BlackElo")br=v;else if(k=="TimeControl")tc=v;
  else if(k=="Result")result=v;else if(k=="Termination")term=v;
 }
 string cause()const{
  if(lower(term)=="time forfeit")return "clock";
  if(lower(term)!="normal")return "other";
  if(result=="1/2-1/2")return "board_draw";
  if(result!="1-0"&&result!="0-1")return "unknown";
  string s=lastsan;while(!s.empty()&&(s.back()=='!'||s.back()=='?'))s.pop_back();
  return !s.empty()&&s.back()=='#'?"checkmate":"normal_decisive_nonmate";
 }
 bool bot()const{return white=="BOT"||black=="BOT";}
 bool tournament()const{auto e=lower(event);return e.find("tournament")!=string::npos||e.find("arena")!=string::npos||e.find("swiss")!=string::npos;}
 bool allowed()const{return lower(term)=="normal"||lower(term)=="time forfeit";}
};
const set<string> controls={"60+0","180+0","180+2","300+0","600+0","600+5"};
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 string out=argc>1?argv[1]:"out";
 ofstream sample(out+"/audit.pgn"),audit(out+"/audit.tsv");
 if(!sample||!audit)throw runtime_error("output directory missing");
 audit<<"event\twhite_title\tblack_title\twhite_elo\tblack_elo\tcontrol\tresult\ttermination\tplies\tcause\n";
 array<ll,8> stages{};ll missing=0,unrecognized=0;
 map<string,ll> events,terms;
 // mean-rating bin, gap bin, exact equal-strength flag, termination, result, plies.
 map<tuple<int,int,int,string,string,int>,pair<ll,ll>> hist;
 map<tuple<string,int,int,int,string,string,int>,pair<ll,ll>> extended;
 map<tuple<string,string,string>,ll> control_counts;
 Game g;bool active=false;string l;
 auto finish=[&](){
  if(!active)return;
  if(stages[0]<20000)audit<<g.event<<'\t'<<g.white<<'\t'<<g.black<<'\t'<<g.wr<<'\t'<<g.br<<'\t'<<g.tc<<'\t'<<g.result<<'\t'<<g.term<<'\t'<<g.plies<<'\t'<<g.cause()<<'\n';
  ++stages[0];++events[g.event.substr(0,g.event.find(" https://"))];++terms[g.term];
  if(stages[0]%5000000==0)cerr<<"Games read: "<<stages[0]<<'\n';
  if(g.bot())return;++stages[1];
  if(g.tournament())return;++stages[2];
  if(!g.allowed())return;++stages[3];
  if(controls.count(g.tc)){
   string cause=g.cause();
   ++control_counts[{g.tc,"eligible",cause}];
   int w=rating(g.wr),b=rating(g.br);
   if(w<0||b<0)++control_counts[{g.tc,"missing_rating",cause}];
   else if(abs(w-b)>=1000)++control_counts[{g.tc,"gap_ge_1000",cause}];
   else if(g.result!="1-0"&&g.result!="0-1"&&g.result!="1/2-1/2")++control_counts[{g.tc,"unknown_result",cause}];
   else{
    int gap=w-b,rb=floorbin(w+b,100)/2,gb=floorbin(gap,gap>=-200&&gap<200?25:50);
    ++control_counts[{g.tc,"histogram",cause}];
    auto &v=extended[{g.tc,rb,gb,abs(gap)<50,cause,g.result,g.plies}];
    ++v.first;v.second+=gap;
   }
  }
  if(g.tc!="180+0")return;++stages[4];
  bool board=lower(g.term)=="normal";
  bool decisive=g.result=="1-0"||g.result=="0-1";
  if(board){++stages[5];if(decisive)++stages[6];}
  int w=rating(g.wr),b=rating(g.br);
  if(w<0||b<0){++missing;return;}
  int gap=w-b;
  if(board&&decisive&&abs(gap)<400)++stages[7];
  if(abs(gap)>=400)return;
  if(!decisive&&g.result!="1/2-1/2"){++unrecognized;return;}
  int rb=floorbin(w+b,100)/2,gb=floorbin(gap,gap>=-200&&gap<200?25:50);
  auto &v=hist[{rb,gb,abs(gap)<50,board?"board":"clock",g.result,g.plies}];
  ++v.first;v.second+=gap;
 };
 while(getline(cin,l)){
  if(!l.empty()&&l.back()=='\r')l.pop_back();
  if(l.rfind("[Event ",0)==0){finish();g=Game{};active=true;}
  if(!active)continue;
  if(stages[0]<20000)sample<<l<<'\n';
  if(!l.empty()&&l[0]=='['){g.tag(l);continue;}
  if(!l.empty()&&(stages[0]<20000||(!g.bot()&&!g.tournament()&&g.allowed()&&controls.count(g.tc))))g.moves(l);
 }
 if(cin.bad())throw runtime_error("input read failed");
 finish();
 ofstream c(out+"/counts.csv"),h(out+"/hist.csv"),t(out+"/tags.tsv");
 c<<"stage,count\n";
 const char* names[]={"all","no_bots","no_tournaments","normal_or_time","180+0","board","decisive","gap_lt_400"};
 for(int i=0;i<8;++i)c<<names[i]<<','<<stages[i]<<'\n';
 c<<"missing_ratings_180+0,"<<missing<<"\nunknown_result_in_gap,"<<unrecognized<<'\n';
 h<<"rating,gap,equal,termination,result,plies,count,gap_sum\n";
 for(auto& [k,v]:hist){auto [r,d,e,t,o,p]=k;h<<r<<','<<d<<','<<e<<','<<t<<','<<o<<','<<p<<','<<v.first<<','<<v.second<<'\n';}
 t<<"type\tvalue\tcount\n";for(auto& [k,v]:events)t<<"Event\t"<<k<<'\t'<<v<<'\n';for(auto& [k,v]:terms)t<<"Termination\t"<<k<<'\t'<<v<<'\n';
 ofstream x(out+"/extended_hist.csv"),y(out+"/control_counts.csv");
 x<<"control,rating,gap,equal,cause,result,plies,count,gap_sum\n";
 for(auto& [k,v]:extended){auto [tc,r,d,e,cause,o,p]=k;x<<tc<<','<<r<<','<<d<<','<<e<<','<<cause<<','<<o<<','<<p<<','<<v.first<<','<<v.second<<'\n';}
 y<<"control,stage,cause,count\n";
 for(auto& [k,n]:control_counts){auto [tc,s,cause]=k;y<<tc<<','<<s<<','<<cause<<','<<n<<'\n';}
 if(!x||!y)throw runtime_error("extended output write failed");
 if(!c||!h||!t||!sample||!audit)throw runtime_error("output write failed");
 if(!stages[0])throw runtime_error("no games parsed");
}
