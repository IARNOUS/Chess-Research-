// Phase J extractor with UTC day diagnostic only; identical support and eligibility.
#define main original_aggregate_main
#include "../../src/parse_extended.cpp"
#undef main
#include <unordered_map>
#include <unordered_set>
#include <cstdint>
#include <memory>
#include <sstream>
#include <vector>

static uint64_t gid(const string& s) {
  const string p="https://lichess.org/";
  if(s.rfind(p,0)!=0 || s.size()!=p.size()+8) throw runtime_error("missing/malformed selected game site");
  uint64_t n=0; for(char c:s.substr(p.size())) {
    int x=c>='0'&&c<='9'?c-'0':c>='A'&&c<='Z'?c-'A'+10:c>='a'&&c<='z'?c-'a'+36:-1;
    if(x<0)throw runtime_error("invalid selected game id");
    n=n*62+x;
  } return n;
}
static string tagval(const string& l){auto q=l.find('"'),r=l.rfind('"');return q==string::npos||r<=q?"":l.substr(q+1,r-q-1);}
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 if(argc!=4)throw runtime_error("usage: composition_extract SUPPORT.tsv EPHEMERAL_DIRECTORY YYYY.MM");
 ifstream sup(argv[1]);if(!sup)throw runtime_error("support missing");
 map<tuple<string,int,int>,int> support;
 map<int,unique_ptr<ofstream>> out;
 string ctrl;int band,g8,group;
 while(sup>>ctrl>>band>>g8>>group){
  if(!controls.count(ctrl)||g8<=0||group<0||!support.emplace(make_tuple(ctrl,band,g8),group).second)throw runtime_error("invalid support");
  if(!out.count(group)){
   out[group]=make_unique<ofstream>(string(argv[2])+"/group-"+to_string(group)+".csv");
   if(!*out[group])throw runtime_error("cannot open ephemeral group");
   *out[group]<<"gap8,sign,window,cause,y,white_id,black_id,utc_day\n";
  }
 }
 if(support.empty()||!sup.eof())throw runtime_error("bad support file");
 unordered_map<string,uint32_t> players;
 unordered_set<uint64_t> seen;
 auto code=[&](const string& s){if(s.empty())throw runtime_error("missing player");auto q=players.emplace(lower(s),uint32_t(players.size()+1));return q.first->second;};
 Game g;bool active=false;string line,white,black,site,date;ll raw=0,selected=0,missing_day=0;
 auto finish=[&](){
  if(!active)return;
  ++raw;if(raw%5000000==0)cerr<<"Player scan games: "<<raw<<'\n';
  if(g.bot()||g.tournament()||!g.allowed()||!controls.count(g.tc)||g.plies<=0)return;
  if(g.result!="1-0"&&g.result!="0-1")return;
  int w=rating(g.wr),b=rating(g.br);if(w<0||b<0)return;
  int d=w-b;if(d< -400||d>=400)return;
  int t=(g.plies+1)/2,win=t>=16&&t<=20?0:t>=46&&t<=50?6:-1;
  if(win<0)return;
  int width=d>=-200&&d<200?25:50,gb=floorbin(d,width);
  int signed8=(2*gb+width)/25,ba=floorbin(w+b,400)/2;
  auto it=support.find({g.tc,ba,abs(signed8)});if(it==support.end())return;
  string cause=g.cause();int c=cause=="checkmate"?0:cause=="normal_decisive_nonmate"?1:cause=="clock"?2:-1;
  if(c<0)return;
  if(!g.ended||white.empty()||black.empty()||lower(white)==lower(black))throw runtime_error("invalid selected game/players");
  if(!seen.insert(gid(site)).second)throw runtime_error("duplicate selected game id");
  uint32_t wi=code(white),bi=code(black);
  int day=0;
  if(date.size()==10 && date.substr(0,7)==argv[3] && date[7]=='.' && isdigit(static_cast<unsigned char>(date[8])) && isdigit(static_cast<unsigned char>(date[9]))) {
    day=(date[8]-'0')*10+date[9]-'0'; if(day<1||day>31)day=0;
  }
  if(!day)++missing_day;
  *out.at(it->second)<<abs(signed8)<<','<<(signed8>0?1:-1)<<','<<win<<','<<c<<','<<(g.result=="1-0")<<','<<wi<<','<<bi<<','<<day<<'\n';
  ++selected;
 };
 while(getline(cin,line)){
  if(!line.empty()&&line.back()=='\r')line.pop_back();
  if(line.rfind("[Event ",0)==0){finish();g=Game{};white.clear();black.clear();site.clear();date.clear();active=true;}
  if(!active)continue;
  if(!line.empty()&&line[0]=='['){
   g.tag(line);
   if(line.rfind("[White ",0)==0)white=tagval(line);
   if(line.rfind("[Black ",0)==0)black=tagval(line);
   if(line.rfind("[Site ",0)==0)site=tagval(line);
   if(line.rfind("[UTCDate ",0)==0)date=tagval(line);
  }else if(!line.empty()&&!g.bot()&&!g.tournament()&&g.allowed()&&controls.count(g.tc))g.moves(line);
 }
 if(cin.bad())throw runtime_error("bad input stream");
 finish();for(auto& p:out){p.second->flush();if(!*p.second)throw runtime_error("file write failed");}
 if(!raw||!selected)throw runtime_error("empty cohort");
 cerr<<"PHASE_J_RECEIPT {\"raw\":"<<raw<<",\"selected\":"<<selected<<",\"players\":"<<players.size()<<",\"groups\":"<<out.size()<<",\"missing_day\":"<<missing_day<<"}\n";
}

