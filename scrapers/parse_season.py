import re,json,sys
d=sys.argv[1];out={}
for t in "SAS HOU BOS LAL DET OKC DAL DEN WAS NOP BRK CHO MIL SAC".split():
  h=open(f'{d}/tm_{t}.html',encoding='utf8').read().replace('<!--','').replace('-->','')
  m=re.search(r'<table[^>]*id="per_game_stats".*?</table>',h,re.S) or re.search(r'<table[^>]*id="per_game".*?</table>',h,re.S)
  if not m: print(t,'no table',re.findall(r'<table[^>]*id="([^"]+)"',h)[:12]);continue
  out[t]={}
  for r in re.findall(r'<tr[^>]*>(.*?)</tr>',m.group(0),re.S):
    c={k:re.sub('<[^>]+>','',v) for k,v in re.findall(r'<t[dh][^>]*data-stat="([^"]+)"[^>]*>(.*?)</t[dh]>',r,re.S)}
    n=c.get('name_display') or c.get('player')
    if not n or not c.get('games') and not c.get('g'): continue
    try: out[t][n]=dict(g=int(c.get('games') or c.get('g')),mp=float(c.get('mp_per_g') or 0),pts=float(c.get('pts_per_g') or 0),trb=float(c.get('trb_per_g') or 0),ast=float(c.get('ast_per_g') or 0),fg3=float(c.get('fg3_per_g') or 0))
    except Exception as e: pass
json.dump(out,open(f'{d}/season.json','w'))
print({t:len(v) for t,v in out.items()})
