import re,json,sys,glob,collections
d=sys.argv[1]
g=json.load(open(f'{d}/gl.json'))
P=collections.defaultdict(lambda:collections.defaultdict(list))  # team->player->list of games
def mp(s):
  if ':' in s: a,b=s.split(':'); return int(a)+int(b)/60
  return 0.0
for t,G in g.items():
  for x in G[-5:]:
    h=open(f"{d}/box/{x['box']}.html",encoding='utf8').read().replace('<!--','').replace('-->','')
    tb=re.search(r'<table[^>]*id="box-'+t+r'-game-basic".*?</table>',h,re.S)
    ta=re.search(r'<table[^>]*id="box-'+t+r'-game-advanced".*?</table>',h,re.S)
    usg={}
    if ta:
      for r in re.findall(r'<tr[^>]*>(.*?)</tr>',ta.group(0),re.S):
        nm=re.search(r'data-stat="player"[^>]*>(.*?)</th>',r,re.S); u=re.search(r'<td[^>]*data-stat="usg_pct"[^>]*>(.*?)</td>',r)
        if nm and u: usg[re.sub('<[^>]+>','',nm.group(1))]=u.group(1)
    seen=set()
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>',tb.group(0),re.S):
      nm=re.search(r'data-stat="player"[^>]*>(.*?)</th>',r,re.S)
      if not nm: continue
      name=re.sub('<[^>]+>','',nm.group(1))
      if name in('Starters','Reserves','Team Totals') : continue
      c={k:re.sub('<[^>]+>','',v) for k,v in re.findall(r'<td[^>]*data-stat="([^"]+)"[^>]*>(.*?)</td>',r,re.S)}
      if 'reason' in c or not c.get('mp'):
        P[t][name].append(dict(date=x['date'],dnp=True)); continue
      P[t][name].append(dict(date=x['date'],mp=mp(c['mp']),pts=int(c['pts'] or 0),trb=int(c['trb'] or 0),ast=int(c['ast'] or 0),fg3=int(c['fg3'] or 0),fga=int(c['fga'] or 0),usg=float(usg.get(name) or 0)))
json.dump(P,open(f'{d}/players_l5.json','w'))
for t in P:
  rows=[]
  for n,L in P[t].items():
    pl=[z for z in L if not z.get('dnp')]
    if not pl: continue
    k=len(pl); a=lambda f:sum(z[f] for z in pl)/k
    rows.append((a('mp'),n,k,a('pts'),a('trb'),a('ast'),a('fg3'),a('usg'),[round(z['mp']) for z in pl],[z['pts'] for z in pl]))
  rows.sort(reverse=True)
  print(f"== {t}")
  for r in rows[:9]:
    print(f"  {r[1]:24s} GP{r[2]} MIN {r[0]:4.1f} PTS {r[3]:4.1f} REB {r[4]:4.1f} AST {r[5]:3.1f} 3PM {r[6]:3.1f} USG {r[7]:4.1f}  min{r[8]} pts{r[9]}")
