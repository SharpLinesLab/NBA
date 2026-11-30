"""Walk-forward backtest of the Edge Desk fair-line model.
Every prediction uses only games completed BEFORE that game's date (same season).
Evaluated on games where both teams have >=10 games played that season."""
import json,sys,math,itertools
import numpy as np
from datetime import date
G=json.load(open(sys.argv[1]))
d2=lambda s:date.fromisoformat(s)
teams=sorted({g['h'] for g in G}|{g['a'] for g in G}); ix={t:i for i,t in enumerate(teams)}

def srs(prior):
  # least-squares ratings: margin = r_h - r_a + hca ; ratings sum to 0
  n=len(teams); A=np.zeros((len(prior)+1,n+1)); b=np.zeros(len(prior)+1)
  for k,g in enumerate(prior):
    A[k,ix[g['h']]]=1;A[k,ix[g['a']]]=-1;A[k,n]=1;b[k]=g['hpts']-g['apts']
  A[-1,:n]=1
  x=np.linalg.lstsq(A,b,rcond=None)[0]; return x[:n],x[n]

rows=[]
for season in ('2026','2027'):
  S=[g for g in G if g['season']==season]
  dates=sorted({g['date'] for g in S})
  for dt in dates:
    prior=[g for g in S if g['date']<dt]; today=[g for g in S if g['date']==dt]
    if len(prior)<100: continue
    R,hca_fit=srs(prior)
    hist={t:[g for g in prior if t in (g['h'],g['a'])] for t in teams}
    LGo=np.mean([g['hortg'] for g in prior]+[g['aortg'] for g in prior]); LGp=np.mean([g['pace'] for g in prior])
    def tm(t):
      H=hist[t]; mar=[(g['hpts']-g['apts'])*(1 if g['h']==t else -1) for g in H]
      o=[g['hortg'] if g['h']==t else g['aortg'] for g in H]; d=[g['aortg'] if g['h']==t else g['hortg'] for g in H]
      p=[g['pace'] for g in H]; last=d2(H[-1]['date']) if H else None
      return dict(n=len(H),srs=R[ix[t]],l5=np.mean(mar[-5:]),o=np.mean(o),d=np.mean(d),p=np.mean(p),o5=np.mean(o[-5:]),d5=np.mean(d[-5:]),p5=np.mean(p[-5:]),last=last)
    for g in today:
      h,a=tm(g['h']),tm(g['a'])
      if min(h['n'],a['n'])<10: continue
      b2b=lambda T:1 if T['last'] and (d2(dt)-T['last']).days==1 else 0
      rows.append(dict(season=season,date=dt,h=g['h'],a=g['a'],margin=g['hpts']-g['apts'],total=g['hpts']+g['apts'],
        hs=h['srs'],as_=a['srs'],h5=h['l5'],a5=a['l5'],hb=b2b(h),ab=b2b(a),
        ho=h['o'],hd=h['d'],ao=a['o'],ad=a['d'],hp=h['p'],ap=a['p'],ho5=h['o5'],hd5=h['d5'],ao5=a['o5'],ad5=a['d5'],hp5=h['p5'],ap5=a['p5'],LGo=LGo,LGp=LGp))
json.dump(rows,open(sys.argv[2],'w'))
print('evaluated games:',len(rows),{s:sum(r['season']==s for r in rows) for s in('2026','2027')})
