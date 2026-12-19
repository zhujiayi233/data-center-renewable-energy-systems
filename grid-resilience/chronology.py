"""Energy accounting and AC flow. Power columns apply forward until the next time stamp."""
from model import *
from functools import lru_cache

def save(name,data):
    with (ROOT/'results'/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=data[0].keys())
        w.writeheader()
        w.writerows(data)
@lru_cache(None)
def ac(solar,charge):
    dispatch(solar,-charge,1,'132-A')
    solve()
    return dict(B_pct=branch['132-B'].GetAttribute('c:loading'),POI_pu=bus[11].GetAttribute('m:u'),
        POI_MW=-branch['T-plant'].GetAttribute('m:P:bushv'),MinV_pu=min(b.GetAttribute('m:u') for b in bus.values()),
        MaxV_pu=max(b.GetAttribute('m:u') for b in bus.values()),
        MaxBranch_pct=max(o.GetAttribute('c:loading') for o in branch.values() if o.IsEnergized()))

timeline=[]
summary=[]
T=7200
for percent in (10,50,80,90):
    start=2.*percent
    limit=round((180-start)*3600/(.96*30))
    for policy in ('Stop','Handoff'):
        # Magnitude of charging is held over each interval. A midpoint rule
        # integrates the linear 60 s ramp exactly at 1 s time steps.
        ramp=policy=='Handoff' and 30<=limit<T-30
        steps=set(range(0,T+1,60))
        if 0<=limit<=T: steps.add(limit)
        if ramp: steps.update(range(limit-30,limit+31))
        steps=sorted(steps)
        stored=start
        cut=charge_ac=over=net=0.
        reached=None
        for t,end in zip(steps,steps[1:]+[T]):
            if reached is None and stored>=180-1.e-7:reached=t
            if ramp:
                charge=round(max(0.,min(30.,(limit+30-(t+end)/2)*.5)),6)
            else:
                charge=30. if t<limit else 0.
            solar=70+charge if policy=='Handoff' else 100.
            dt=end-t
            res=ac(solar,charge)
            timeline.append(dict(Initial_pct=percent,Policy=policy,Time_s=t,Duration_s=dt,SOC_pct=stored/2,
                                  PV_MW=solar,BESS_MW=-charge,Collector_MW=solar-charge,**res))
            charge_ac+=charge*dt/3600
            stored+=charge*.96*dt/3600
            cut+=(100.-solar)*dt/3600
            net+=res['POI_MW']*dt/3600
            if res['B_pct']>100:over+=dt
            assert 20.-1e-6<=stored<=180.+1e-6
        assert abs(stored-min(180,start+30*.96*T/3600))<1.e-6
        assert (policy=='Stop' and over==max(0,T-limit)) or (policy=='Handoff' and over==0)
        summary.append(dict(Initial_pct=percent,Policy=policy,Uninterrupted_room_s=limit,
            At90_s=reached if reached is not None else '',Final_pct=stored/2,AC_charge_MWh=charge_ac,
            Stored_gain_MWh=stored-start,Curtail_MWh=cut,POI_MWh=net,Overload_s=over))
save('chronology.csv',timeline)
save('energy.csv',summary)
print(len(timeline),'samples;',ac.cache_info())
