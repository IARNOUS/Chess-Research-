// Reuse the original verified PGN parser's tag, move and eligibility semantics.
// Compile from repository: g++ -std=c++17 -O3 research_support/phase_g/dependence_sample.cpp -o sample
#define main original_aggregate_main
#include "../../src/parse_extended.cpp"
#undef main
#include <unordered_map>
#include <unordered_set>
#include <cstdint>
#include <iomanip>

static uint64_t mix(uint64_t x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
static uint64_t idhash(const string& s){uint64_t h=14695981039346656037ULL;for(unsigned char c:s){h^=c;h*=1099511628211ULL;}return mix(h);}
static string tagval(const string& l){auto q=l.find('"'),r=l.rfind('"');return q==string::npos||r<=q?"":l.substr(q+1,r-q-1);}
static string gameid(const string& s){
  const string prefix="https://lichess.org/";
  if(s.rfind(prefix,0)!=0 || s.size()!=prefix.size()+8)return "";
  string x=s.substr(prefix.size());for(unsigned char c:x)if(!isalnum(c))return "";return x;
}
int main(int argc,char**argv){
  ios::sync_with_stdio(false);cin.tie(nullptr);
  if(argc!=5){cerr<<"Usage: sample MONTH COMPLETE_GAME_LIMIT(0=full) HASH_MOD OUT_CSV\n";return 2;}
  string month=argv[1];ll limit=stoll(argv[2]);uint64_t mod=stoull(argv[3]);if(!mod||limit<0)return 2;
  ofstream out(argv[4]);if(!out)return 2;
  out<<"month,control,band,gap_abs,sign,window,y,white_id,black_id,sample_prob\n"<<setprecision(17);
  // Names are transient in-process only. No username/game ID is stored in outputs.
  unordered_map<string,uint32_t> ids;unordered_set<string> unique_games;
  auto code=[&](const string& s){auto q=ids.emplace(lower(s),uint32_t(ids.size()+1));return q.first->second;};
  Game g;string wn,bn,site,line;bool active=false;ll n=0,eligible=0,selected=0,invalid=0;
  auto finish=[&](){
    ++n;
    if(g.bot()||g.tournament()||!g.allowed()||g.tc!="180+0")return;
    int w=rating(g.wr),b=rating(g.br);
    if(w<0||b<0||g.plies<=0||abs(w-b)>=1000)return;
    if(g.result!="1-0"&&g.result!="0-1")return;
    if(g.cause()!="checkmate"&&g.cause()!="normal_decisive_nonmate"&&g.cause()!="clock")return;
    int band=floorbin(w+b,400)/2; // floor(mean/200)*200
    if(band!=1000&&band!=2200)return;
    int d=w-b;if(d< -400||d>=400)return;
    int time=(g.plies+1)/2,win=time>=46&&time<=50?1:time>=16&&time<=20?0:-1;
    if(win<0)return;
    ++eligible;
    string id=gameid(site);
    if(id.empty()||wn.empty()||bn.empty()||lower(wn)==lower(bn)||!g.ended){++invalid;return;}
    if(idhash(id)%mod)return;
    if(!unique_games.insert(id).second)throw runtime_error("Duplicate selected game ID");
    int gap=floorbin(d,d>=-200&&d<200?25:50);
    double gm=(gap+(gap>=-200&&gap<200?12.5:25.))/100.;
    auto wi=code(wn),bi=code(bn);
    out<<month<<",180+0,"<<band<<','<<abs(gm)<<','<<(gm>0?1:-1)<<','<<win<<','<<(g.result=="1-0")<<','<<wi<<','<<bi<<','<<1./mod<<'\n';
    ++selected;
  };
  while(getline(cin,line)){
    if(!line.empty()&&line.back()=='\r')line.pop_back();
    if(line.rfind("[Event ",0)==0){
      if(active)finish();
      if(limit&&n==limit)break; // only finish games delimited by next Event
      g=Game{};wn.clear();bn.clear();site.clear();active=true;
    }
    if(!active)continue;
    if(!line.empty()&&line[0]=='['){
      g.tag(line);
      if(line.rfind("[White ",0)==0)wn=tagval(line);
      if(line.rfind("[Black ",0)==0)bn=tagval(line);
      if(line.rfind("[Site ",0)==0)site=tagval(line);
    }else if(!line.empty()&&!g.bot()&&!g.tournament()&&g.allowed()&&g.tc=="180+0")g.moves(line);
  }
  // For a full verified archive, EOF closes the last complete game.
  // For a prefix, reaching EOF early is a hard failure, not a partial estimate.
  if(!limit&&active&&!cin.bad())finish();
  if(cin.bad()||(limit&&n!=limit)||invalid||!out)throw runtime_error("Incomplete prefix, missing IDs/results or output error");
  cerr<<"{\"complete_games\":"<<n<<",\"eligible\":"<<eligible<<",\"selected\":"<<selected<<",\"players\":"<<ids.size()<<",\"invalid\":"<<invalid<<",\"hash_mod\":"<<mod<<"}\n";
}
