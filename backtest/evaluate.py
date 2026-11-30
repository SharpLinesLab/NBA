import json,sys,math
import numpy as np
R=json.load(open(sys.argv[1]))
Phi=lambda z:0.5*(1+math.erf(z/math.sqrt(2)))
def arr(rows,k): return np.array([r[k] for r in rows],float)
tr=[r for r in R if r['season']=='2026']; te=[r for r in R if r['season']=='2027']
def feats(rows):
  return dict(ds=arr(rows,'hs')-arr(rows,'as_'),d5=arr(rows,'h5')-arr(rows,'a5'),b=arr(rows,'ab')-arr(rows,'hb'),y=arr(rows,'margin'),win=(arr(rows,'margin')>0).astype(float))
def pred(F,W,REG,HCA,B2B): return (1-W)*(1-REG)*F['ds']+W*F['d5']+HCA+B2B*F['b']
def metrics(F,p,sig):
  e=F['y']-p; P=np.array([Phi(x/sig) for x in p]); P=np.clip(P,1e-4,1-1e-4)
  return dict(n=len(p),rmse=float(np.sqrt(np.mean(e**2))),mae=float(np.mean(abs(e))),bias=float(np.mean(e)),
    winacc=float(np.mean((p>0)==(F['y']>0))),brier=float(np.mean((P-F['win'])**2)),logloss=float(-np.mean(F['win']*np.log(P)+(1-F['win'])*np.log(1-P))))
Ftr,Fte=feats(tr),feats(te)
show=lambda name,m:print(f"{name:44s} n={m['n']:4d} RMSE {m['rmse']:5.2f} MAE {m['mae']:5.2f} bias {m['bias']:+5.2f} SU-acc {m['winacc']:.1%} Brier {m['brier']:.4f} LogL {m['logloss']:.4f}")
print("=== MARGIN MODEL (home margin) ===")
for lab,F in (('2026 (in-sample season)',Ftr),('2027 to date (out-of-sample)',Fte)):
  print('--',lab)
  base=np.full(len(F['y']),2.0); show('Baseline: home team by 2',metrics(F,base,12.5))
  show('v0 live: season SRS only',metrics(F,pred(F,0,.35,2,1.5),12.5))
  show('v1 live: 65% season + 35% L5',metrics(F,pred(F,.35,.35,2,1.5),12.5))
  show('L5 margin only',metrics(F,pred(F,1,0,2,1.5),12.5))
# grid fit on 2026 only
best=None
for W in np.arange(0,.61,.05):
  for REG in np.arange(0,.61,.05):
    X=np.c_[np.ones(len(Ftr['y'])),Ftr['b']]; base=(1-W)*(1-REG)*Ftr['ds']+W*Ftr['d5']
    coef=np.linalg.lstsq(X,Ftr['y']-base,rcond=None)[0]
    rm=np.sqrt(np.mean((Ftr['y']-base-X@coef)**2))
    if best is None or rm<best[0]: best=(rm,W,REG,*coef)
rm,W,REG,HCA,B2B=best
sig=float(np.sqrt(np.mean((Ftr['y']-pred(Ftr,W,REG,HCA,B2B))**2)))
print(f"\nFitted on 2026: W5={W:.2f} REG={REG:.2f} HCA={HCA:.2f} B2B={B2B:.2f} sigma={sig:.2f}")
show('Fitted model, 2026 (in-sample)',metrics(Ftr,pred(Ftr,W,REG,HCA,B2B),sig))
show('Fitted model, 2027 (OUT-OF-SAMPLE)',metrics(Fte,pred(Fte,W,REG,HCA,B2B),sig))
# sensitivity: L5 weight curve on 2026 with fitted REG/HCA/B2B
print("\nL5-weight sensitivity (2026 RMSE | 2027 RMSE):", ' '.join(f"{w:.2f}:{metrics(Ftr,pred(Ftr,w,REG,HCA,B2B),sig)['rmse']:.2f}|{metrics(Fte,pred(Fte,w,REG,HCA,B2B),sig)['rmse']:.2f}" for w in (0,.1,.2,.35,.5)))
# calibration of win prob, all games, fitted model
F={k:np.r_[Ftr[k],Fte[k]] for k in Ftr}; p=pred(F,W,REG,HCA,B2B); P=np.array([Phi(x/sig) for x in p])
print("\nWin-prob calibration (fitted, both seasons):")
for lo in np.arange(.0,1,.1):
  m=(P>=lo)&(P<lo+.1)
  if m.sum()>=15: print(f"  model {lo:.0%}-{lo+.1:.0%}: n={m.sum():4d} predicted {P[m].mean():.1%} actual {F['win'][m].mean():.1%}")
# big-edge check: games where |model margin| large -> does favourite cover its own predicted margin half the time?
e=F['y']-p; print(f"\nResidual SD by |pred margin|: <5: {e[abs(p)<5].std():.2f} (n={int((abs(p)<5).sum())}), 5-10: {e[(abs(p)>=5)&(abs(p)<10)].std():.2f}, >=10: {e[abs(p)>=10].std():.2f} (n={int((abs(p)>=10).sum())})")
print(f"Does model over-predict big favourites? mean(actual-pred)*sign(pred) for |pred|>=8: {np.mean(e[abs(p)>=8]*np.sign(p[abs(p)>=8])):+.2f} (n={int((abs(p)>=8).sum())})")
# TOTALS
print("\n=== TOTALS MODEL ===")
def tot(rows,LGfix=None,REGt=.35,W=.35):
  out=[]
  for r in rows:
    LG=LGfix or r['LGo']; LP=r['LGp']; rg=lambda x,m:m+(x-m)*(1-REGt)
    O=lambda o,o5:(1-W)*rg(o,LG)+W*o5
    Oh,Dh,Oa,Da=O(r['ho'],r['ho5']),O(r['hd'],r['hd5']),O(r['ao'],r['ao5']),O(r['ad'],r['ad5'])
    pace=((1-W)*(r['hp']+r['ap'])/2+W*(r['hp5']+r['ap5'])/2)
    out.append(((Oa+Dh-LG)+(Oh+Da-LG))*pace/100)
  return np.array(out)
for lab,rows in (('2026',tr),('2027',te)):
  y=arr(rows,'total')
  for name,p in (('live formula, LG fixed 114.6',tot(rows,114.6)),('LG = league avg to date',tot(rows))):
    e=y-p; print(f"{lab} {name:32s} RMSE {np.sqrt(np.mean(e**2)):5.2f} MAE {np.mean(abs(e)):5.2f} bias(actual-model) {np.mean(e):+5.2f}  SD {e.std():.2f}")
  print(f"{lab} league avg ORtg to date at last game: {rows[-1]['LGo']:.1f}, pace {rows[-1]['LGp']:.1f}")
