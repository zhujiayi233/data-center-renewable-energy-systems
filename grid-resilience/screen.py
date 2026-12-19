"""Single-branch scans. All calculated values come from independent AC power flows."""
from model import *
def save(name,data):
    with (ROOT/'results'/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=data[0].keys())
        w.writeheader()
        w.writerows(data)

def connected(outage):
    keep={9}
    for _ in bus:
        for e in edges:
            pair={int(e['From']),int(e['To'])}
            if e['Label']!=outage and pair & keep:
                keep.update(pair)
    assert set(loads)<=keep
    return keep

def topology(outage,solar,p,factor,cap=False):
    keep=connected(outage)
    online=[k for k in sources if k in keep]
    weights={1:72.3,2:163.,3:85.}
    dispatch(solar if 12 in keep else 0,p if 12 in keep else 0,factor,compensate=cap)
    for i,o in bus.items(): o.outserv=int(i not in keep)
    for o in (pcs,pv): o.outserv=int(12 not in keep)
    net=315*factor-pcs.pgini-pv.pgini
    for i,o in sources.items():
        o.outserv=int(i not in keep)
        o.bustp='SL' if i==online[0] else 'PV'
        o.pgini=net*weights[i]/sum(weights[j] for j in online) if i in online else 0.
    live=[]
    for e in edges:
        k=e['Label']
        status=k!=outage and {int(e['From']),int(e['To'])}<=keep
        for sw in breakers[k]:sw.on_off=int(status)
        branch[k].outserv=int(not status)
        if status:live.append(k)
    solve()
    assert all(bus[k].IsEnergized() for k in keep)
    v={k:bus[k].GetAttribute('m:u') for k in sorted(keep)}
    loading={k:branch[k].GetAttribute('c:loading') for k in live}
    bad=[]
    if 12 not in keep:bad.append('PLANT_LOST')
    if min(v.values())<.95:bad.append('LOW_V')
    if max(v.values())>1.05:bad.append('HIGH_V')
    if max(loading.values())>100.00001:bad.append('OVERLOAD')
    gen={}
    for i in online:
        o=sources[i]
        mw=o.GetAttribute('m:P:bus1')
        mv=o.GetAttribute('m:Q:bus1')
        gen['G%d_MW'%i]=mw
        gen['G%d_Mvar'%i]=mv
        if mw<10-1e-5 or mw>[0,250,300,270][i]+1e-5 or abs(mv)>300.00001:bad.append('G%d_LIMIT'%i)
    current=pcs.GetAttribute('m:I:bus1')*math.sqrt(3)*33/55 if 12 in keep else 0.
    if current>1.00001:bad.append('PCS_CURRENT')
    return dict(Outage=outage or 'Intact',Status='|'.join(bad) or 'OK',Plant_connected=int(12 in keep),
            PV_MW=pv.pgini,BESS_MW=pcs.pgini,MinV_pu=min(v.values()),MinBus=min(v,key=v.get),
            MaxV_pu=max(v.values()),MaxBus=max(v,key=v.get),Peak_pct=max(loading.values()),PeakBranch=max(loading,key=loading.get),
            PCS_Ipu=current,Slack=online[0],**{'V%d_pu'%i:v.get(i,'') for i in bus},
            **{k+'_pct':loading.get(k,'') for k in branch},
            **{f'G{i}_{u}':gen.get(f'G{i}_{u}','') for i in sources for u in ('MW','Mvar')})
runs=[]
for mode,pv0,p0,load in [('Noon',100,0,1.),('Charge',100,-30,1.),('Full',70,0,1.),('Evening',0,50,1.08),('Night',0,-50,.82)]:
    for outage in ['',*branch]:
        row=topology(outage,pv0,p0,load)
        runs.append(dict(Mode=mode,**row))
        if row['Status']!='OK':print(mode,outage,row['Status'],round(row['MinV_pu'],4),row['PeakBranch'],round(row['Peak_pct'],2))
save('screen.csv',runs)
assert len(runs)==70 and sum(r['Plant_connected']==0 for r in runs)==10
assert runs[0]['Status']=='OK'
topology('',0,0,1)
limits=[]
for requested in (-25,25):
    for p in (-50,-40,-30,0,30,40,50):
        def test(magnitude):
            q=math.copysign(magnitude,requested)
            dispatch(0,p,1,q=q)
            solve()
            u=bus[12].GetAttribute('m:u')
            s=math.hypot(p,q)
            current=pcs.GetAttribute('m:I:bus1')*math.sqrt(3)*33/55
            assert abs(pcs.GetAttribute('m:P:bus1')-p)<1.e-4 and abs(pcs.GetAttribute('m:Q:bus1')-q)<1.e-4
            assert abs(s/(55*u)-current)<1.e-5
            return dict(P_MW=p,Requested_Mvar=requested,Applied_Mvar=q,Collector_pu=u,S_MVA=s,I_pu=current,
                MinV_pu=min(b.GetAttribute('m:u') for b in bus.values()),MaxV_pu=max(b.GetAttribute('m:u') for b in bus.values()))
        lower,upper=0.,min(abs(requested),math.sqrt(55**2-p*p))
        record=test(upper)
        if record['I_pu']>1:
            assert test(lower)['I_pu']<=1.
            for _ in range(24):
                mid=(lower+upper)/2
                if test(mid)['I_pu']>1: upper=mid
                else: lower=mid
            record=test(lower)
        assert record['I_pu']<=1.00001 and record['S_MVA']<=55.00001
        limits.append(record)
save('capability.csv',limits)
print('70 screen rows, 14 converter points')
