"""Build the study cases and event sets, then export a standalone project."""
from diagram import *
def save(name,data):
    with (ROOT/'results'/name).open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)

pv.iSimModel=pcs.iSimModel=4 # constant-power RMS input, Pext in MW
battery_model.initEnergy=160.
pcs.desc=['50 MW / 55 MVA, charge is negative. SOC window 20 to 180 MWh.',
          'Initial study energy 160 MWh. SOC-dependent schedules are in chronology.py.',
          'RMS uses prescribed steps, not a vendor controller.']
specs=[
('01 Intact - PV 100 MW',100,0,1,'',0,0),
('02 A open - no response',100,0,1,'132-A',0,0),
('03 A open - charge 30 MW',100,-30,1,'132-A',0,0),
('04 SOC 90 - no fallback',100,0,1,'132-A',0,0),
('05 SOC 90 - PV to 70 MW',70,0,1,'132-A',0,0),
('06 B open - charge 30 MW',100,-30,1,'132-B',0,0),
('07 Line 4-5 out - POI control',100,-30,1,'4-5',1,0),
('08 Line 4-5 out - C5 on',100,-30,1,'4-5',1,1),
('09 Evening - discharge 50',0,50,1.08,'',0,0),
('10 Intact - charge 30 MW',100,-30,1,'',0,0),
('11 RMS - delayed charging',100,0,1,'',0,0),
('12 RMS - full battery PV cut',100,0,1,'',0,0),
('13 RMS - control unavailable',100,0,1,'',0,0)]
def dynamics(idx):
    events=app.GetFromStudyCase('IntEvt')
    create(events,'EvtSwitch','01 Open A',time=1.,p_target=branch['132-A'],i_switch=0)
    if idx!=13:
        for i in range(1,7):
            create(events,'EvtParam','%02d '%(i+1)+('Charge' if idx==11 else 'Curtail PV'),
                  time=1.2+.1*(i-1),p_target=pcs if idx==11 else pv,
                  variable='Pext',value=str(-5*i if idx==11 else 100-5*i))
    inc=app.GetFromStudyCase('ComInc')
    inc.iopt_sim='rms'
    inc.iopt_net='sym'
    inc.tstart=0.
    inc.dtgrd=.005
    res=app.GetFromStudyCase('ElmRes')
    inc.p_resvar=res
    for obj,key in [(bus[11],'m:u'),(bus[12],'m:u'),(branch['132-B'],'c:loading'),(branch['132-A'],'m:I:bus1'),
                    (pcs,'m:P:bus1'),(pcs,'m:I:bus1'),(pv,'m:P:bus1')]:
        res.AddVariable(obj,key)
    app.GetFromStudyCase('ComSim').tstop=3.
cases=[]
folder=case.GetParent()
soc_scenario=app.IsScenarioAttribute('ElmStorage','initEnergy')
print('SOC per scenario:',soc_scenario)
for i,(name,*args) in enumerate(specs,1):
    if i==1:
        c=case
        c.loc_name=name
    else:
        c=folder.AddCopy(case,name)
        assert c.Activate()==0
        active=app.GetActiveScenario()
        if active: assert active.Deactivate(0)==0
    dispatch(*args)
    if soc_scenario: battery_model.initEnergy=180. if i in (4,5,12) else 160.
    s=app.SaveAsScenario(name,1)
    assert s and s.loc_name==name
    dia.Show()
    if i>=11: dynamics(i)
    cases.append(c)
results=[]
for i,c in enumerate(cases,1):
    assert c.Activate()==0
    assert app.GetActiveScenario().loc_name==c.loc_name
    assert app.GetFromStudyCase('ComLdf').Execute()==0
    record=dict(Case=c.loc_name,PV_MW=pv.GetAttribute('m:P:bus1'),BESS_MW=pcs.GetAttribute('m:P:bus1'),
        PCS_Mvar=pcs.GetAttribute('m:Q:bus1'),POI_pu=bus[11].GetAttribute('m:u'),
        POI_MW=-branch['T-plant'].GetAttribute('m:P:bushv'),Bus5_pu=bus[5].GetAttribute('m:u'),
        MinV_pu=min(b.GetAttribute('m:u') for b in bus.values()),
        Peak132_current_pct=max(branch[k].GetAttribute('c:loading') for k in ['132-A','132-B'] if branch[k].IsEnergized()),
        MaxV_pu=max(b.GetAttribute('m:u') for b in bus.values()),
        MaxBranch_pct=max(o.GetAttribute('c:loading') for o in branch.values() if o.IsEnergized()),
        StoredInit_MWh=battery_model.initEnergy)
    results.append(record)
    print(c.loc_name,record['Peak132_current_pct'],record['MinV_pu'])
    if i in (1,2,3,5,7,8):
        dia.Show()
        app.Rebuild(2)
        render('results/SLD_%02d.svg'%i)
save('cases.csv',results)
assert case.Activate()==0
dia.Show()
solve()
project.Deactivate()
export('GridResilience_132kV.pfd')
print('Export complete')
