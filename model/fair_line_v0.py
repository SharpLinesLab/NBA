from math import erf,sqrt
R={ # ORtg, DRtg, Pace, SRS  (Basketball-Reference 2026-27, pulled 2026-11-30)
'SAS':(118.6,107.1,98.0,11.59),'HOU':(122.8,112.9,96.6,10.17),'BOS':(115.6,107.8,95.3,5.36),
'LAL':(118.8,112.5,98.3,5.52),'DET':(115.0,109.5,96.5,3.27),'OKC':(114.5,112.3,98.6,2.73),
'DAL':(114.3,113.1,98.7,2.35),'DEN':(117.3,116.8,97.5,1.16),'WAS':(111.1,117.7,97.7,-7.75),
'NOP':(111.7,118.9,99.9,-6.60),'BKN':(112.3,120.8,98.0,-10.30),'CHA':(107.0,116.8,94.6,-11.02),
'MIL':(109.9,120.4,99.2,-9.23),'SAC':(107.4,120.6,99.2,-8.78)}
LG=114.6; LP=98.2; REG=0.35; HCA=2.0; B2B=1.5
b2b={'BOS','DEN','DET','LAL','SAC','NOP','SAS'}
G=[('DEN','DET',-1.5,216.5),('WAS','CHA',-2.5,214.5),('LAL','HOU',-7.5,223.5),('OKC','BKN',+8.5,225.5),
   ('BOS','DAL',None,None),('SAS','MIL',+13.5,223.5),('NOP','SAC',None,None)]
r=lambda x,m:m+(x-m)*(1-REG)
Phi=lambda z:0.5*(1+erf(z/sqrt(2)))
for a,h,hs,tot in G:
  oa,da,pa,sa=R[a];oh,dh,ph,sh=R[h]
  marg=r(sh,0)-r(sa,0)+HCA+(B2B if a in b2b else 0)-(B2B if h in b2b else 0)
  pace=r((pa+ph)/2,LP)
  pts=(r(oa,LG)+r(dh,LG)-LG + r(oh,LG)+r(da,LG)-LG)*pace/100
  s=f"{a}@{h}: model home margin {marg:+.1f}, total {pts:.1f}, home win {Phi(marg/12.5):.1%}"
  if hs is not None:
    # hs = market home spread expressed as home favored by -hs? use home line value
    homefav=-hs
    s+=f" | mkt home {hs:+} ; P(home covers)={Phi((marg-homefav)/12.5):.1%} ; P(over {tot})={1-Phi((tot-pts)/18):.1%}"
  print(s)
