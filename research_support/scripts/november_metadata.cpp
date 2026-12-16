// Supplemental November metadata reducer; no player names, no raw games retained.
// Reuse the archived parser's cohort and SAN definitions without editing research code.
#define main original_parser_main
#include "../../src/parse_extended.cpp"
#undef main
#include <iomanip>

int main(int argc,char**argv){
 if(argc!=2)throw runtime_error("output directory required");
 string out=argv[1];
 map<tuple<string,int,int,string,string>,ll> exactgap;
 map<tuple<string,int,int,string,string,string,int>,ll> openings;
 map<tuple<string,int,string,string,string>,ll> calendar;
 map<tuple<string,string,string>,ll> coverage;
 map<string,ll> totals;
 Game g; string eco,date,time,l; bool active=false,hasclk=false,haseval=false;
 auto extra=[&](const string& line){
  auto sp=line.find(' '),q=line.find('"'),r=line.rfind('"');
  if(sp==string::npos||q==string::npos||r<=q)return;
  auto k=line.substr(1,sp-1),v=line.substr(q+1,r-q-1);
  if(k=="ECO")eco=v;else if(k=="UTCDate")date=v;else if(k=="UTCTime")time=v;
 };
 auto finish=[&](){
  if(!active)return;
  ++totals["raw"];
  if(g.bot()||g.tournament()||!g.allowed()||!controls.count(g.tc))return;
  ++totals["eligible"];
  int w=rating(g.wr),b=rating(g.br);
  if(w<0||b<0||abs(w-b)>=1000)return;
  if(g.result!="1-0"&&g.result!="0-1"&&g.result!="1/2-1/2")return;
  ++totals["histogram"];
  int gap=w-b,band=floorbin(w+b,400)/2;
  string cause=g.cause(),res=g.result;
  // Exact signed gaps, rating band, control and terminal outcome, without duration.
  ++exactgap[{g.tc,band,gap,cause,res}];
  // Coarse gap strata, opening family A–E, and 10-ply duration bins (200+ retained).
  int gb=floorbin(gap,100);
  string family=eco.size()==3&&eco[0]>='A'&&eco[0]<='E'&&isdigit((unsigned char)eco[1])&&isdigit((unsigned char)eco[2])?eco.substr(0,1):"unknown";
  ++openings[{g.tc,band,gb,cause,res,family,min(g.plies/10*10,200)}];
  // Daily and hourly marginal counts only; no player-level records.
  string day=date.size()==10&&date[4]=='.'&&date[7]=='.'&&all_of(date.begin(),date.end(),[](char c){return isdigit((unsigned char)c)||c=='.';})?date:"unknown";
  int hour=-1;
  if(time.size()==8&&isdigit((unsigned char)time[0])&&isdigit((unsigned char)time[1])&&time[2]==':'){
    int h=stoi(time.substr(0,2));if(h<24)hour=h;
  }
  ++calendar[{g.tc,hour,day,cause,res}];
  ++coverage[{g.tc,cause,hasclk?(haseval?"both":"clock_only"):(haseval?"eval_only":"neither")}];
 };
 while(getline(cin,l)){
  if(!l.empty()&&l.back()=='\r')l.pop_back();
  if(l.rfind("[Event ",0)==0){finish();g=Game{};eco.clear();date.clear();time.clear();hasclk=haseval=false;active=true;}
  if(!active||l.empty())continue;
  if(l[0]=='['){g.tag(l);extra(l);continue;}
  if(!g.bot()&&!g.tournament()&&g.allowed()&&controls.count(g.tc)){
   if(l.find("[%clk ")!=string::npos)hasclk=true;
   if(l.find("[%eval ")!=string::npos)haseval=true;
   g.moves(l);
  }
 }
 if(cin.bad())throw runtime_error("input failure");
 finish();
 ofstream a(out+"/exact_gap_counts.csv"),b(out+"/opening_family_duration.csv"),c(out+"/calendar_counts.csv"),d(out+"/annotation_coverage.csv"),e(out+"/counts.csv");
 a<<"control,band_lower,raw_gap,cause,result,count\n";
 for(auto&[k,v]:exactgap){auto&[tc,r,gap,cause,res]=k;a<<tc<<','<<r<<','<<gap<<','<<cause<<','<<res<<','<<v<<'\n';}
 b<<"control,band_lower,gap_bin_lower,cause,result,eco_family,plies_bin_lower,count\n";
 for(auto&[k,v]:openings){auto&[tc,r,gap,cause,res,family,p]=k;b<<tc<<','<<r<<','<<gap<<','<<cause<<','<<res<<','<<family<<','<<p<<','<<v<<'\n';}
 c<<"control,utc_hour,utc_date,cause,result,count\n";
 for(auto&[k,v]:calendar){auto&[tc,h,day,cause,res]=k;c<<tc<<','<<h<<','<<day<<','<<cause<<','<<res<<','<<v<<'\n';}
 d<<"control,cause,annotation_presence,count\n";
 for(auto&[k,v]:coverage){auto&[tc,cause,label]=k;d<<tc<<','<<cause<<','<<label<<','<<v<<'\n';}
 e<<"stage,count\n";for(auto&[k,v]:totals)e<<k<<','<<v<<'\n';
 if(!a||!b||!c||!d||!e||!totals["raw"])throw runtime_error("output failure");
}
