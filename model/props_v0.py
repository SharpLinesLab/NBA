import json,sys
d=sys.argv[1]
S=json.load(open(f'{d}/season.json'));P=json.load(open(f'{d}/players_l5.json'))
DR={'SAS':107.1,'HOU':112.9,'BOS':107.8,'LAL':112.5,'DET':109.5,'OKC':112.3,'DAL':113.1,'DEN':116.8,'WAS':117.7,'NOP':118.9,'BRK':120.8,'CHO':116.8,'MIL':120.4,'SAC':120.6}
PA={'SAS':98.0,'HOU':96.6,'BOS':95.3,'LAL':98.3,'DET':96.5,'OKC':98.6,'DAL':98.7,'DEN':97.5,'WAS':97.7,'NOP':99.9,'BRK':98.0,'CHO':94.6,'MIL':99.2,'SAC':99.2}
LG=114.6;LP=98.2
# (team, opp, player, minutes override or None, note)
L=[('WAS','CHO','Anthony Davis',None,''),('WAS','CHO','AJ Dybantsa',None,''),('WAS','CHO','Kyshawn George',None,''),('WAS','CHO','Trae Young',None,''),
('CHO','WAS','Naz Reid',None,''),('CHO','WAS','Brandon Miller',None,''),('CHO','WAS','Coby White',None,''),('CHO','WAS','Moussa Diabaté',None,''),
('MIL','SAS',"Kel'el Ware",30,'Turner OUT'),('MIL','SAS','Tyler Herro',None,''),('MIL','SAS','Brayden Burries',None,''),
('HOU','LAL','Alperen Şengün',None,'Adams OUT'),('HOU','LAL','Kevin Durant',None,''),('HOU','LAL','Amen Thompson',None,''),
('OKC','BRK','Shai Gilgeous-Alexander',None,''),('OKC','BRK','Isaiah Hartenstein',None,''),('OKC','BRK','Ajay Mitchell',None,''),
('BRK','OKC','Julius Randle',None,''),('BRK','OKC','Michael Porter Jr.',None,''),('BRK','OKC',"Day'Ron Sharpe",None,''),
('DAL','BOS','Cooper Flagg',None,'')]
print(f"{'player':24s} {'min':>4} | {'PTS':>5} {'REB':>5} {'AST':>5} {'PRA':>5} {'3PM':>4} | season PTS/REB/AST  L5 PTS/REB/AST  matchup")
for t,o,n,mo,note in L:
  s=S[t].get(n); f=[z for z in P[t].get(n,[]) if not z.get('dnp')]
  if not s or not f: print(n,'missing');continue
  m5=sum(z['mp'] for z in f)/len(f)
  mins=mo or round(0.5*s['mp']+0.5*m5,1)
  rate=lambda k:0.6*(s[k]/s['mp'])+0.4*(sum(z[k] for z in f)/sum(z['mp'] for z in f))
  pace=((PA[t]+PA[o])/2)/LP; dfac=1+0.5*(DR[o]-LG)/LG*4  # dampened: opp DRtg vs league, scoring only
  pts=rate('pts')*mins*pace*dfac; reb=rate('trb')*mins*pace; ast=rate('ast')*mins*pace; fg3=rate('fg3')*mins*pace*dfac
  l5=[sum(z[k] for z in f)/len(f) for k in('pts','trb','ast')]
  print(f"{n:24s} {mins:4.1f} | {pts:5.1f} {reb:5.1f} {ast:5.1f} {pts+reb+ast:5.1f} {fg3:4.1f} | {s['pts']:.1f}/{s['trb']:.1f}/{s['ast']:.1f} ({s['g']}g)  {l5[0]:.1f}/{l5[1]:.1f}/{l5[2]:.1f} ({len(f)}g)  x{dfac:.2f} {note}")
