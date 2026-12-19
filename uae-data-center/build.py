from diagram import *
from specs import specs

def evaluate(name):
    run()
    row=dict(Case=name,**totals())
    flags=[]
    if row['MinV_pu']<.95 or row['MaxV_pu']>1.05:flags.append('VOLTAGE')
    if row['MaxBranch_pct']>100.0001:flags.append('BRANCH')
    for s in centers:
        data=info(s)
        row.update({s+'_'+k:v for k,v in data.items()})
        assert abs(data['DC_MW']-1000)<.001
        for j in '12':
            k=s+'GT'+j
            p,q=read(k),read(k,'m:Q:bus1')
            if p<-.001 or p>275.001 or abs(q)>210.001 or math.hypot(p,q)>350.001:flags.append(k)
        if data['Diesel_MW']>600.001:flags.append(s+'DG')
        if data['Import_MW']<-.01:flags.append(s+'_EXPORT')
        for j in '1234':
            k=s+'B'+j
            if abs(read(k))>200.001 or read(k,'m:I:bus1')*math.sqrt(3)*33>220.001:flags.append(k)
        row[s+'_InitSOC_pct']=storage[s+'B1'].initEnergy/6
        row[s+'_OnlineBESS']=sum(active(s+'B'+j) for j in '1234')
    row['Flags']='|'.join(flags) or 'OK'
    return row
if __name__=='__main__':
    folder=case.GetParent()
    cases=[]
    for i,(name,cfg) in enumerate(specs,1):
        if i==1:
            c=case
            c.loc_name=name
        else:
            c=folder.AddCopy(case,name)
            assert c.Activate()==0
            old=app.GetActiveScenario()
            if old:assert old.Deactivate(0)==0
        configure(**cfg)
        sc=app.SaveAsScenario(name,1)
        assert sc and sc.loc_name==name
        dia.Show()
        cases.append(c)
    records=[]
    for i,c in enumerate(cases,1):
        assert c.Activate()==0
        assert app.GetActiveScenario().loc_name==c.loc_name
        m=evaluate(c.loc_name)
        print(c.loc_name,m['Flags'],*[round(m['A_'+k],2) for k in ('Import_MW','BESS_MW','GT1_MW','GT1_Mvar','Diesel_MW')],round(m['MaxBranch_pct'],2))
        records.append(m)
        if i in (1,5,11,12,13,14):
            dia.Show()
            app.Rebuild(2)
            render('results/Case%02d.svg'%i)
    save('cases.csv',records)
    assert case.Activate()==0
    dia.Show()
    run()
    project.Deactivate()
    export('Data_Center_Grid_System_for_UAE.pfd')
    print('PFD ready')
