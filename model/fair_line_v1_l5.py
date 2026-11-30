import json,sys
from math import erf,sqrt
g=json.load(open(sys.argv[1]))
S={'SAS':(118.6,107.1,98.0,11.59),'HOU':(122.8,112.9,96.6,10.17),'BOS':(115.6,107.8,95.3,5.36),
'LAL':(118.8,112.5,98.3,5.52),'DET':(115.0,109.5,96.5,3.27),'OKC':(114.5,112.3,98.6,2.73),
'DAL':(114.3,113.1,98.7,2.35),'DEN':(117.3,116.8,97.5,1.16),'WAS':(111.1,117.7,97.7,-7.75),
'NOP':(111.7,118.9,99.9,-6.60),'BRK':(112.3,120.8,98.0,-10.30),'CHO':(107.0,116.8,94.6,-11.02),
'MIL':(109.9,120.4,99.2,-9.23),'SAC':(107.4,120.6,99.2,-8.78)}
# drop L5 games where a core player who is expected to play tonight (not on the 5 AM report) sat
EXCL={'WAS':['2026-11-28'],'MIL':['2026-11-28'],'OKC':['2026-11-22']}
LG=114.6;LP=98.2;REG=0.35;HCA=2.0;B2B=1.5;W5=0.35
b2b={'BOS','DEN','DET','LAL','SAC','NOP','SAS'}
Phi=lambda z:0.5*(1+erf(z/sqrt(2)))
def l5(t,excl=True):
  G=[x for x in g[t] if not(excl and x['date'] in EXCL.get(t,[]))][-5:]
  n=len(G);return (sum(x['ortg'] for x in G)/n,sum(x['drtg'] for x in G)/n,sum(x['pace'] for x in G)/n)
def team(t):
  o,d,p,srs=S[t];o5,d5,p5=l5(t)
  rs=srs*(1-REG); net5=(o5-d5)*p5/100
  r=(1-W5)*rs+W5*net5
  O=(1-W5)*(LG+(o-LG)*(1-REG))+W5*o5; D=(1-W5)*(LG+(d-LG)*(1-REG))+W5*d5; P=(1-W5)*p+W5*p5
  return r,O,D,P
G=[('DEN','DET',-1.5,216.5),('WAS','CHO',-2.5,214.5),('LAL','HOU',-7.5,223.5),('OKC','BRK',8.5,225.5),('BOS','DAL',None,None),('SAS','MIL',13.5,223.5),('NOP','SAC',None,None)]
for a,h,hs,tot in G:
  ra,Oa,Da,Pa=team(a);rh,Oh,Dh,Ph=team(h)
  m=rh-ra+HCA+(B2B if a in b2b else 0)-(B2B if h in b2b else 0)
  pace=(Pa+Ph)/2; pts=((Oa+Dh-LG)+(Oh+Da-LG))*pace/100
  s=f"{a}@{h}: fair home {(-m):+.1f} | total {pts:.1f}"
  if hs is not None: s+=f" | mkt home {hs:+} -> P(home cov) {Phi((m+hs)/12.5):.1%}, P(away cov) {1-Phi((m+hs)/12.5):.1%}; P(over {tot}) {1-Phi((tot-pts)/18):.1%}"
  print(s)
