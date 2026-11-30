import re,json,sys,os
d=sys.argv[1]; out={}
for t in "SAS HOU BOS LAL DET OKC DAL DEN WAS NOP BRK CHO MIL SAC".split():
  h=open(f'{d}/gl_{t}.html',encoding='utf8').read().replace('<!--','').replace('-->','')
  m=re.search(r'<table[^>]*id="[^"]+".*?</table>',h,re.S)
  G=[]
  for r in re.findall(r'<tr[^>]*>(.*?)</tr>',m.group(0),re.S):
    c={k:re.sub('<[^>]+>','',v) for k,v in re.findall(r'data-stat="([^"]+)"[^>]*>(.*?)</t[dh]>',r,re.S)}
    bx=re.search(r'/boxscores/(\w+)\.html',r)
    if not bx or not c.get('team_off_rtg'): continue
    G.append(dict(date=c['date'],loc=c['game_location'],opp=c['opp_name_abbr'],res=c['team_game_result'],pts=int(c['team_game_score']),opp_pts=int(c['opp_team_game_score']),ortg=float(c['team_off_rtg']),drtg=float(c['team_def_rtg']),pace=float(c['pace']),efg=c['efg_pct'],oefg=c['opp_efg_pct'],box=bx.group(1)))
  out[t]=G
json.dump(out,open(f'{d}/gl.json','w'))
for t,G in out.items():
  L=G[-5:]; n=len(L)
  print(f"{t}: L5 {sum(g['res']=='W' for g in L)}-{sum(g['res']=='L' for g in L)}  ORtg {sum(g['ortg'] for g in L)/n:.1f} DRtg {sum(g['drtg'] for g in L)/n:.1f} Net {sum(g['ortg']-g['drtg'] for g in L)/n:+.1f} Pace {sum(g['pace'] for g in L)/n:.1f} | "+', '.join(f"{g['date'][5:]} {g['loc'] or 'v'}{g['opp']} {g['res']} {g['pts']}-{g['opp_pts']}" for g in L))
