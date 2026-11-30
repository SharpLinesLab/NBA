import re,json,sys,glob,os
root=sys.argv[1]; games={}
for y in ('2026','2027'):
  for f in sorted(glob.glob(f'{root}/{y}/gl_*.html')):
    t=os.path.basename(f)[3:6]
    h=open(f,encoding='utf8').read().replace('<!--','').replace('-->','')
    ids=re.findall(r'<table[^>]*id="([^"]+)"',h)
    m=re.search(r'<table[^>]*id="[^"]+".*?</table>',h,re.S)
    n=0
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>',m.group(0),re.S):
      c={k:re.sub('<[^>]+>','',v) for k,v in re.findall(r'<t[dh][^>]*data-stat="([^"]+)"[^>]*>(.*?)</t[dh]>',r,re.S)}
      bx=re.search(r'/boxscores/(\w+)\.html',r)
      if not bx or not c.get('team_off_rtg'): continue
      n+=1
      home = c['game_location']!='@'
      g=games.setdefault(bx.group(1),dict(season=y,date=c['date']))
      side='h' if home else 'a'
      g[side]=t; g[side+'pts']=int(c['team_game_score']); g[side+'ortg']=float(c['team_off_rtg']); g['pace']=float(c['pace'])
    if n<70 and y=='2026' or n<15: print('short',y,t,n,ids[:4])
G=[g for g in games.values() if 'h' in g and 'a' in g]
G.sort(key=lambda g:g['date'])
json.dump(G,open(f'{root}/games.json','w'))
from collections import Counter
print(len(G),Counter(g['season'] for g in G), G[0]['date'],G[-1]['date'])
