// Exact Phase N replay. Raw player identifiers and records remain ephemeral.
#define main archive_histogram_main
#include "src/parse_extended.cpp"
#undef main
#include <unordered_map>
#include <unordered_set>
#include <cstdint>
#include <vector>
#include <limits>
const vector<string> ctrls={"60+0","180+0","180+2","300+0","600+0","600+5"};
string tagval(const string& l){auto q=l.find('"'),r=l.rfind('"');return q==string::npos||r<=q?"":l.substr(q+1,r-q-1);}
uint64_t gid(const string& s){
 const string p="https://lichess.org/";
 if(s.rfind(p,0)!=0||s.size()!=p.size()+8)throw runtime_error("malformed selected site");
 uint64_t n=0;for(char c:s.substr(p.size())){
 int x=c>='0'&&c<='9'?c-'0':c>='A'&&c<='Z'?c-'A'+10:c>='a'&&c<='z'?c-'a'+36:-1;
 if(x<0)throw runtime_error("invalid game id");n=n*62+x;}
 return n;
}
// Fixed FNV-1a then SplitMix avalanche; hash only for diagnostic disjoint halves.
unsigned half(const string& name){
 uint64_t h=14695981039346656037ULL;
 for(unsigned char c:name){h^=c;h*=1099511628211ULL;}
 h=(h^(h>>30))*0xbf58476d1ce4e5b9ULL;h=(h^(h>>27))*0x94d049bb133111ebULL;h^=h>>31;
 return h&1ULL;
}
struct Rec{uint32_t a,b;uint16_t cell;uint8_t y,pad;};
static_assert(sizeof(Rec)==12,"binary file layout mismatch");
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 if(argc!=2)throw runtime_error("usage: gradient_extract EPHEMERAL_DIR");
 string dir=argv[1];ofstream out[6];
 for(int i=0;i<6;++i){out[i].open(dir+"/control-"+to_string(i)+".bin",ios::binary);if(!out[i])throw runtime_error("cannot open");}
 unordered_map<string,uint32_t> players;unordered_set<uint64_t> seen;
 auto code=[&](const string& s){if(players.size()>=UINT32_MAX-1)throw runtime_error("too many players");return players.emplace(s,uint32_t(players.size()+1)).first->second;};
 // Separate descriptive player-half checks for board-odds fit; same event eligibility and all-duration denominators.
 static ll denom[6][8][8][2]={},counts[6][8][8][2][10][2]={};
 Game g;bool active=false;string line,white,black,site;ll raw=0,selected=0,half_games=0;
 auto finish=[&](){
  if(!active)return;
  ++raw;if(raw%5000000==0)cerr<<"Games: "<<raw<<'\n';
  if(g.bot()||g.tournament()||!g.allowed()||g.plies<=0)return;
  auto it=find(ctrls.begin(),ctrls.end(),g.tc);if(it==ctrls.end())return;int c=it-ctrls.begin();
  if(g.result!="1-0"&&g.result!="0-1"&&g.result!="1/2-1/2")return;
  int w=rating(g.wr),b=rating(g.br);if(w<0||b<0)return;
  int d=w-b,band=floorbin(w+b,400)/2;if(d< -100||d>=100||band<600||band>2000)return;
  int gap=(floorbin(d,25)+100)/25,t=(g.plies+1)/2;
  string a=lower(white),z=lower(black);if(a.empty()||z.empty()||a==z){cerr<<"Invalid players at raw game "<<raw<<", selected prior="<<selected<<"\n";throw runtime_error("invalid players");}
  string cause=g.cause();int board=cause=="checkmate"?0:cause=="normal_decisive_nonmate"?1:-1;
  unsigned h=half(a);if(h==half(z)){
   int r=(band-600)/200;denom[c][r][gap][h]++;half_games++;
   if(board>=0&&t>=6&&t<=55)counts[c][r][gap][h][(t-6)/5][board]++;
  }
  if(band<800||g.result=="1/2-1/2")return;
  int j=t>=11&&t<=20?0:t>=41&&t<=50?1:-1;if(j<0)return;
  int causeid=board>=0?0:cause=="clock"?1:-1;if(causeid<0)return;
  if(!g.ended){cerr<<"Selected record without final result token at raw game "<<raw<<", selected prior="<<selected<<", plies="<<g.plies<<"\n";throw runtime_error("unfinished selected game");}
  uint64_t id;
  try{id=gid(site);}catch(const exception&){cerr<<"Invalid selected site at raw game "<<raw<<", selected prior="<<selected<<"\n";throw;}
  if(!seen.insert(id).second){cerr<<"Duplicate at raw game "<<raw<<", selected prior="<<selected<<"\n";throw runtime_error("duplicated selected game");}
  int k=(((band-800)/200*8+gap)*2+j)*2+causeid;
  Rec r{code(a),code(z),uint16_t(k),uint8_t(g.result=="1-0"),0};
  out[c].write(reinterpret_cast<const char*>(&r),sizeof(r));selected++;
 };
 while(getline(cin,line)){
  if(!line.empty()&&line.back()=='\r')line.pop_back();
  if(line.rfind("[Event ",0)==0){finish();g=Game{};white.clear();black.clear();site.clear();active=true;}
  if(!active)continue;
  if(!line.empty()&&line[0]=='['){g.tag(line);if(line.rfind("[White ",0)==0)white=tagval(line);if(line.rfind("[Black ",0)==0)black=tagval(line);if(line.rfind("[Site ",0)==0)site=tagval(line);}
  else if(!line.empty()&&!g.bot()&&!g.tournament()&&g.allowed()&&controls.count(g.tc))g.moves(line);
 }
 if(cin.bad())throw runtime_error("bad input");finish();
 for(auto& s:out){s.flush();if(!s)throw runtime_error("write error");}
 ofstream h(dir+"/halves.csv");h<<"control,band,gap_index,half,window,n,checkmate,nonmate\n";
 for(int c=0;c<6;++c)for(int r=0;r<8;++r)for(int g=0;g<8;++g)for(int a=0;a<2;++a)for(int t=0;t<10;++t)
  h<<ctrls[c]<<','<<600+200*r<<','<<g<<','<<a<<','<<t+1<<','<<denom[c][r][g][a]<<','<<counts[c][r][g][a][t][0]<<','<<counts[c][r][g][a][t][1]<<'\n';
 h.flush();if(!h||!raw||!selected)throw runtime_error("empty extraction or failed write");
 cerr<<"REPLAY_RECEIPT {\"raw\":"<<raw<<",\"selected\":"<<selected<<",\"players\":"<<players.size()<<",\"same_half_games\":"<<half_games<<"}\n";
}
