"""Build standalone PowerFactory project, verify all saved study cases and run sunny-day dispatch."""
from diagram import *
from time import perf_counter

def save(name, records):
    with (ROOT/'results'/name).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)

def read_flow():
    a,b=branch['132-A'],branch['132-B']
    tr=branch['T-plant']
    v=[o.GetAttribute('m:u') for o in bus.values()]
    currents=[line.GetAttribute('c:loading') if all(s.on_off for s in breakers[k]) else 0.
              for k,line in [('132-A',a),('132-B',b)]]
    smva=max(line.GetAttribute('m:S:'+end) for k,line in [('132-A',a),('132-B',b)]
              if all(s.on_off for s in breakers[k]) for end in ['bus1','bus2'])
    p=pcs.GetAttribute('m:P:bus1')
    q=pcs.GetAttribute('m:Q:bus1')
    assert abs(q)<=25.0001 and math.hypot(p,q)<=55.0001 and abs(p)<=50.0001
    assert abs(p-pcs.pgini)<1e-5 and abs(pv.pgini-pv.GetAttribute('m:P:bus1'))<1e-5
    return dict(PV_MW=pv.pgini,BESS_MW=pcs.pgini,PCS_Mvar=q,Collector_MW=pv.pgini+pcs.pgini,
                POI_MW=-tr.GetAttribute('m:P:bushv'),POI_Mvar=-tr.GetAttribute('m:Q:bushv'),
                POI_pu=v[10],Collector_pu=v[11],Bus5_pu=v[4],MinV_pu=min(v),MinV_bus=v.index(min(v))+1,
                MaxV_pu=max(v),A_current_pct=currents[0],B_current_pct=currents[1],
                Peak132_current_pct=max(currents),Peak132_MVA_pct=smva/80*100,
                T1_current_pct=branch['T-grid'].GetAttribute('c:loading'),T2_current_pct=tr.GetAttribute('c:loading'))

def build_cases():
    # Inputs in MW. A blank outage means all branches are available.
    specs=[
        ('01 Noon - charge 30 MW',100,-30,1,'',False,False,'shift'),
        ('02 Noon - PV only 100 MW',100,0,1,'',False,False,'raw'),
        ('03 Noon - curtail 30 MW',70,0,1,'',False,False,'capped'),
        ('04 Evening - discharge 50 MW',0,50,1.08,'',False,False,''),
        ('05 Grid - charge 50 MW',0,-50,.82,'',False,False,''),
        ('06 N-1 A off - PV only',100,0,1,'132-A',False,False,'raw'),
        ('07 N-1 A off - charge',100,-30,1,'132-A',False,False,'shift'),
        ('08 N-1 B off - charge',100,-30,1,'132-B',False,False,'shift'),
        ('09 POI V control - charge',100,-30,1,'',True,False,'shift_Q'),
        ('10 N-1 A off - POI V control',100,-30,1,'132-A',True,False,'shift_Q'),
        ('11 N-1 4-5 off - POI V control',100,-30,1,'4-5',True,False,'shift_Q'),
        ('12 N-1 4-5 off - C5 on',100,-30,1,'4-5',True,True,'')]
    benchmark={(r['Outage'],r['Mode']):r for r in rows('data/outages.csv')}
    cases=[]
    folder=case.GetParent()
    for name,solar,p,factor,outage,ctrl,cap,_ in specs:
        if not cases:
            c=case
            c.loc_name=name
        else:
            c=folder.AddCopy(case,name)
            assert c.Activate()==0
            active=app.GetActiveScenario()
            if active: assert active.Deactivate(0)==0
        dispatch(solar,p,factor,outage,ctrl,cap)
        s=app.SaveAsScenario(name,1)
        assert s and s.loc_name==name
        dia.Show()
        cases.append(c)
    results=[]
    checks=[]
    for c,(name,solar,p,factor,outage,ctrl,cap,mode) in zip(cases,specs):
        assert c.Activate()==0
        assert app.GetActiveScenario().loc_name==name
        assert pv.pgini==solar and pcs.pgini==p and abs(loads[7].plini-100*factor)<.001
        assert control.outserv==int(not ctrl) and shunt_switch.on_off==int(cap)
        for k in ['132-A','132-B','4-5']:
            assert all(sw.on_off==int(k!=outage) for sw in breakers[k])

        command=app.GetFromStudyCase('ComLdf')
        assert command.Execute()==0 and app.IsLdfValid(),output.GetContent()[-15:]
        r=read_flow()
        if ctrl: assert abs(r['POI_pu']-1)<1e-5
        results.append(dict(Case=name,Load_MW=315*factor,Outage=outage or 'intact',AVC=int(ctrl),
                            C5_Mvar_nom=10*int(cap),**r))
        print(name,round(r['POI_pu'],6),round(r['POI_MW'],5),round(r['Peak132_current_pct'],3),round(r['MinV_pu'],5))
        if mode:
            ref=benchmark[(outage or 'intact',mode)]
            xy={'POI_MW':'POI_MW','POI_pu':'POI_pu','MinV_pu':'MinV_pu','Peak132_MVA_pct':'Max132Line_pct'}
            checks.append(dict(Case=name,**{k+'_abs_error':abs(r[k]-float(ref[v])) for k,v in xy.items()}))
        if c in (cases[0],cases[5],cases[9],cases[11]):
            app.Rebuild(2)
            render('results/SLD_'+name[:2]+'.svg')
    save('cases.csv',results)
    save('crosscheck.csv',checks)
    assert all(r['POI_pu_abs_error']<1e-5 and r['POI_MW_abs_error']<.001 and r['Peak132_MVA_pct_abs_error']<.01 for r in checks)
    assert results[5]['Peak132_current_pct']>100>results[6]['Peak132_current_pct']
    assert results[10]['Bus5_pu']<.95<results[11]['Bus5_pu']
    assert case.Activate()==0
    dia.Show()
    app.Rebuild(2)
    solve()
    project.Deactivate()
    export('PV100_BESS50_200_132kV.pfd')
    project.Activate()
    if not app.GetActiveStudyCase(): case.Activate()
    print('PFD ready',app.GetActiveScenario().loc_name)

def day():
    profile=rows('data/clear_shift.csv')
    assert len(profile)==288
    summary=[]
    traces=[]
    for mode in ['curtail','shift','shift_AVC']:
        energy=20.0
        samples=[]
        for i,row in enumerate(profile):
            raw,factor=float(row['PVavailable_MW']),float(row['LoadFactor'])
            assert abs(i/12-float(row['HourStart']))<1e-6
            # Integer index ensures 18:00 through 21:55 (48 intervals).
            p=0.
            if mode!='curtail':
                if 216<=i<264:
                    p=min(50.,(energy-20.)*.96*12/(264-i))
                else:
                    p=-min(max(0.,raw-70),50.,max(0.,180-energy)*12/.96)
            solar=min(raw,70.-p)
            energy+=(max(-p,0)*.96-max(p,0)/.96)/12
            assert 19.99999<=energy<=180.00001
            dispatch(solar,p,factor,'',mode=='shift_AVC')
            solve()
            r=read_flow()
            samples.append(dict(Mode=mode,Time='%02d:%02d'%(i//12,i%12*5),Load_MW=315*factor,
                                PV_available_MW=raw,Curtailed_MW=raw-solar,SOC_end_pct=energy/2,**r))
        assert abs(energy-20)<1e-5
        total=lambda k:sum(s[k] for s in samples)/12
        charge=sum(max(-s['BESS_MW'],0.) for s in samples)/12
        discharge=sum(max(s['BESS_MW'],0.) for s in samples)/12
        assert abs(total('PV_available_MW')-total('Curtailed_MW')-total('Collector_MW')-charge+discharge)<1e-5
        v=[s['POI_pu'] for s in samples]
        summary.append(dict(Mode=mode,Curtailed_MWh=total('Curtailed_MW'),Charge_MWh=charge,Discharge_MWh=discharge,
                            POI_MWh=total('POI_MW'),MaxSOC_pct=max(s['SOC_end_pct'] for s in samples),
                            FinalSOC_pct=energy/2,Min_POI_pu=min(v),Max_POI_pu=max(v),
                            MaxAbsQ_Mvar=max(abs(s['PCS_Mvar']) for s in samples)))
        print(summary[-1])
        traces.extend(samples)
    save('sunny_5min.csv',traces)
    save('sunny_summary.csv',summary)

if __name__=='__main__':
    t0=perf_counter()
    (ROOT/'results').mkdir(exist_ok=True)
    build_cases()
    # Scenario snapshots are already exported. Run the time sequence in memory only.
    app.GetActiveScenario().Deactivate(0)
    day()
    print('Finished',round(perf_counter()-t0,2),'s')
