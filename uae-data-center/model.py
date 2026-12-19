"""Synthetic UAE two-campus system, 50 Hz balanced AC network."""
import csv, math, sys, os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
if not os.getenv("PF_HOME"):
    raise SystemExit("Set PF_HOME to the PowerFactory installation directory containing PowerFactory.exe.")
home=Path(os.environ["PF_HOME"])
lib=home/"Python"/("%d.%d"%sys.version_info[:2])
sys.path.append(str(lib))
dll=os.add_dll_directory(str(home))
import powerfactory
app=powerfactory.GetApplicationExt(None,None,'/inMemory /instance UAEStudy')
output=app.GetOutputWindow()
title='Data Center Grid System for UAE'
def rows(filename):
    with (ROOT/filename).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def create(target,cls,label,**properties):
    o=target.CreateObject(cls,label)
    if o is None:
        raise RuntimeError((cls,label,output.GetContent()[-5:]))
    for k,v in properties.items():
        o.SetAttribute(k,v)
    return o
user=app.GetCurrentUser()
parent=user
if user.GetContents(title+'.IntPrj'):
    parent=create(user,'IntFolder','UAE build')
project=app.CreateProject(title,'UAE - Dual Campus',parent)
assert project and app.GetActiveProject()==project
case=app.GetActiveStudyCase()
grid=app.GetProjectFolder('netdat').GetContents('*.ElmNet')[0]
grid.frnom=50
dia=app.GetProjectFolder('dia').GetContents('*.IntGrfnet')[0]
equip=app.GetProjectFolder('equip')
ldf=app.GetFromStudyCase('ComLdf')
ldf.iopt_net=0
ldf.iopt_lim=1
ldf.errlf=0.0001
ldf.iopt_at=0

bus,dev,branch,sw,storage,positions={},{},{},{},{},{}
centers={'A':34,'B':101}
def save(filename,data):
    with (ROOT/'results'/filename).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=data[0].keys())
        w.writeheader()
        w.writerows(data)
def terminal(key,label,kv,x,y,w):
    bus[key]=create(grid,'ElmTerm',label,uknom=kv,iUsage=0,vmin=.95,vmax=1.05)
    positions[key]=(x,y,w)
def wire(key,obj,node,slot='bus1'):
    cub=create(bus[node],'StaCubic',obj.loc_name)
    obj.SetAttribute(slot,cub)
    sw.setdefault(key,[]).append(create(cub,'StaSwitch','CB',on_off=1))
def unit(key,kind,label,node,**spec):
    obj=create(grid,kind,label,**spec)
    dev[key]=obj
    wire(key,obj,node)
    return obj
def pair(key,kind,label,typ,f,t,**spec):
    o=create(grid,kind,label,typ_id=typ,**spec)
    branch[key]=o
    for node,slot in zip([f,t],['bus1','bus2'] if kind=='ElmLne' else ['bushv','buslv']):
        wire(key,o,node,slot)
def trtyp(name,s,u,v,x):
    return create(equip,'TypTr2',name,strn=s,utrn_h=u,utrn_l=v,tr2cn_h='YN',tr2cn_l='YN',nt2ag=0,
                  uktr=x,pcutr=3*s,pfe=0.,curmg=0.)
incoming=trtyp('Grid bank 800 MVA',800,400,132,13)
block=trtyp('Load bank 600 MVA',600,132,33,11)
bat=trtyp('PCS bank 900 MVA',900,132,33,11)
line_type=create(equip,'TypLne','400 kV circuit',aohl_='ohl',uline=400.,sline=2.4,InomAir=2.4,
                 frnom=50.,rline=.025,xline=.29,cline=.012)
gas=create(equip,'TypSym','GT equivalent',sgn=350.,ugn=132.,cosn=.8)
diesel=create(equip,'TypSym','Diesel module equivalent',sgn=62.5,ugn=132.,cosn=.8)
eta=create(equip,'IntEffcurve','Efficiency 96 pct',colPower=[0.,1.],colEfficiency=[.96,.96])
terminal('W','West 400',400,7,83,10)
terminal('E','East 400',400,128,83,10)
for site,x in centers.items():
    terminal(site+'H',site+' 400 kV',400,x,83,20)
    terminal(site,'DC '+site+' 132 kV',132,x,57,58)
    terminal(site+'S',site+' ESS 33',33,x-15,31,26)
    for j,d in [('1',8),('2',23)]:
        terminal(site+j,site+j+' 33 kV',33,x+d,31,13)
for k,i in [('West','W'),('East','E')]:
    unit(k,'ElmXnet',k+' Grid',i,bustp='SL' if i=='W' else 'PV',pgini=300.,usetp=1.02,
         q_min=-2000.,q_max=2000.,snss=20000.,rntxn=.1)
for k,f,t,n in [('West-A','W','AH',38),('A-B','AH','BH',65),('B-East','BH','E',43),('North','W','E',100)]:
    pair(k,'ElmLne',k+' '+str(n)+' km',line_type,f,t,dline=float(n))
for s in centers:
    for j in ('1','2'):
        pair(s+'T'+j,'ElmTr2',s+'T'+j,incoming,s+'H',s)
        pair(s+'S'+j,'ElmTr2',s+'S'+j,bat,s,s+'S')
        for w in ('a','b'):
            pair(s+'L'+j+w,'ElmTr2',s+'L'+j+w,block,s,s+j)
        unit(s+'IT'+j,'ElmLod',s+' IT'+j,s+j,plini=400.,qlini=400*math.tan(math.acos(.99)))
        unit(s+'Aux'+j,'ElmLod',s+' Aux'+j,s+j,plini=100.,qlini=100*math.tan(math.acos(.95)))
        gt=unit(s+'GT'+j,'ElmSym',s+' GT'+j,s,typ_id=gas,pgini=250.,qgini=80.,Pmax_uc=275.,Pmin_uc=0.,
                q_max=210/350,q_min=-210/350)
        gt.desc=['Gas turbine generator. Terminal and step-up equipment referred to 132 kV. 275 MW study limit.']
    dg=unit(s+'DG','ElmSym',s+' DG x12',s,typ_id=diesel,ngnum=12,pgini=0.,qgini=0.,Pmax_uc=50.,Pmin_uc=0.)
    dg.desc=['Backup diesel fleet of 12 x 50 MW blocks, referred to 132 kV. Start and synchronization are assumed.']
    for j in range(1,4):
        k=s+'PV'+str(j)
        obj=unit(k,'ElmGenstat',s+' PV'+str(j),s,sgn=315.,cosn=300/315,Pmax_uc=300.,pgini=300.,qgini=0.)
        obj.aCategory='pv'
    for j in range(1,5):
        k=s+'B'+str(j)
        obj=unit(k,'ElmGenstat',s+' B'+str(j),s+'S',sgn=220.,cosn=200/220,Pmax_uc=200.,Pmin_uc=-200.,
                 q_min=-.4,q_max=.4,pgini=-100.,qgini=0.)
        obj.aCategory='stor'
        cell=create(grid,'ElmStorage',s+' Battery '+str(j),storageType=0,capacity=600.,initEnergy=300.,
                    isMinEnergyLim=1,isMaxEnergyLim=1,minEnergyLim=60.,maxEnergyLim=540.)
        obj.pStorage=cell
        cell.powerPlant=obj
        obj.efficiencyCurveGen=eta
        obj.efficiencyCurveConsum=eta
        storage[k]=cell
        obj.desc=['200 MW / 600 MWh. Charge is negative. Study SOC 10 to 90 percent.']
def set_cb(k,state):
    for b in sw[k]:b.on_off=int(state)
def configure(pv=900.,pcs=-400.,islands='',diesel_mw=0.,outages=(),soc=50.,gt=250.,east=None):
    for k in sw:set_cb(k,k not in outages)
    for s in centers:
        island=s in islands
        if island:
            set_cb(s+'T1',False)
            set_cb(s+'T2',False)
        gt1=dev[s+'GT1']
        gt1.ip_ctrl=int(island)
        gt1.av_mode='constv'
        gt1.usetp=1.015
        gt1.pgini=gt
        dev[s+'GT2'].pgini=gt
        set_cb(s+'DG',island and diesel_mw>0)
        dev[s+'DG'].pgini=diesel_mw/12 if island else 0.
        power=pv if not isinstance(pv,dict) else pv[s]
        batt=pcs if not isinstance(pcs,dict) else pcs[s]
        for j in range(1,4):dev[s+'PV'+str(j)].pgini=power/3
        count=sum((s+'B'+str(j)) not in outages for j in range(1,5))
        for j in range(1,5):
            k=s+'B'+str(j)
            dev[k].pgini=batt/count if k not in outages else 0.
            storage[k].initEnergy=soc*6
    def net(s):
        p0=pv[s] if isinstance(pv,dict) else pv
        b0=pcs[s] if isinstance(pcs,dict) else pcs
        return 1000-p0-b0-gt*(1+int(active(s+'GT2')))
    share=sum(net(s) for s in centers if s not in islands)/2
    dev['East'].pgini=max(0.,share) if east is None else east
def run():
    cmd=app.GetFromStudyCase('ComLdf')
    assert cmd.Execute()==0 and app.IsLdfValid(),output.GetContent()[-12:]
def active(key):
    return all(cb.on_off for cb in sw[key])
def read(key,var='m:P:bus1'):
    return dev[key].GetAttribute(var) if active(key) else 0.
def info(s):
    imp=sum(branch[k].GetAttribute('m:P:bushv') for k in [s+'T1',s+'T2'] if active(k))
    return dict(Import_MW=imp,PV_MW=sum(read(s+'PV'+str(j)) for j in range(1,4)),
        BESS_MW=sum(read(s+'B'+str(j)) for j in range(1,5)),GT1_MW=read(s+'GT1'),GT2_MW=read(s+'GT2'),
        Diesel_MW=read(s+'DG'),GT1_Mvar=read(s+'GT1','m:Q:bus1'),GT2_Mvar=read(s+'GT2','m:Q:bus1'),
        DC_MW=sum(read(s+n+j) for n in ['IT','Aux'] for j in '12'),V132_pu=bus[s].GetAttribute('m:u'),
        Min33_pu=min(bus[s+j].GetAttribute('m:u') for j in 'S12'))
def totals():
    v={k:o.GetAttribute('m:u') for k,o in bus.items()}
    load={k:o.GetAttribute('c:loading') for k,o in branch.items() if active(k)}
    return dict(MinV_pu=min(v.values()),MaxV_pu=max(v.values()),HighestBranch=max(load,key=load.get),
                MaxBranch_pct=max(load.values()),West_MW=read('West'),East_MW=read('East'))
def export(filename):
    cmd=create(user,'ComPfdexport','UAE study export',g_file=str(ROOT/filename),g_objects=[project])
    assert cmd.Execute()==0 and (ROOT/filename).is_file()
