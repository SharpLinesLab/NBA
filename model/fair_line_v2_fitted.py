import json,sys,math,numpy as np
G=[g for g in json.load(open(sys.argv[1])) if g['season']=='2027']
teams=sorted({g['h'] for g in G}|{g['a'] for g in G}); ix={t:i for i,t in enumerate(teams)}
n=len(teams);A=np.zeros((len(G)+1,n+1));b=np.zeros(len(G)+1)
for k,g in enumerate(G): A[k,ix[g['h']]]=1;A[k,ix[g['a']]]=-1;A[k,n]=1;b[k]=g['hpts']-g['apts']
A[-1,:n]=1; x=np.linalg.lstsq(A,b,rcond=None)[0]
l5=lambda t:np.mean([(g['hpts']-g['apts'])*(1 if g['h']==t else -1) for g in G if t in(g['h'],g['a'])][-5:])
W,REG,HCA,B2B,SIG=0.10,0.10,1.53,1.76,14.70
Phi=lambda z:0.5*(1+math.erf(z/math.sqrt(2)))
b2b={'BOS','DEN','DET','LAL','SAC','NOP','SAS'}
for a,h,hl in [('DEN','DET',-1.5),('WAS','CHO',-2.5),('LAL','HOU',-7.5),('OKC','BRK',8.5),('BOS','DAL',None),('SAS','MIL',13.5),('NOP','SAC',None)]:
  m=(1-W)*(1-REG)*(x[ix[h]]-x[ix[a]])+W*(l5(h)-l5(a))+HCA+B2B*((a in b2b)-(h in b2b))
  s=f"{a}@{h}: SRS {a} {x[ix[a]]:+.1f} {h} {x[ix[h]]:+.1f} | fair {h} {-m:+.1f}"
  if hl is not None:
    ph=Phi((m+hl)/SIG); s+=f" | mkt {h} {hl:+} -> {h} cover {ph:.1%}, {a} cover {1-ph:.1%}, edge best side {max(ph,1-ph)-.5:+.1%}"
  print(s)
