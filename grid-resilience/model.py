"""Positive-sequence PowerFactory network using the companion MATPOWER case9 extension."""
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
app=powerfactory.GetApplicationExt(None,None,'/inMemory /instance Resilient132')
output=app.GetOutputWindow()
title='Grid Resilience - PV BESS 132kV'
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
    parent=create(user,'IntFolder','PV BESS temporary build')
project=app.CreateProject(title,'Grid Resilience',parent)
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
kv={**dict.fromkeys(range(1,10),345.),10:132.,11:132.,12:33.}
bus={}
for i,u in kv.items():
    name={10:'10 Grid 132 kV',11:'11 POI 132 kV',12:'12 AC 33 kV'}.get(i,'Bus %02d'%i)
    bus[i]=create(grid,'ElmTerm',name,uknom=u,iUsage=0,vmin=.95,vmax=1.05)
def connect(element,terminal,slot='bus1'):
    cub=create(bus[terminal],'StaCubic',element.loc_name)
    element.SetAttribute(slot,cub)
    return create(cub,'StaSwitch','CB',on_off=1)
sources={}
for i,u in enumerate([1.03,1.02,1.02],1):
    sources[i]=create(grid,'ElmXnet','G%d'%i+(' - Slack' if i==1 else ''),bustp='SL' if i==1 else 'PV',
                      usetp=u,q_max=300.,q_min=-300.,snss=100/[.2,.22,.25][i-1],rntxn=0.)
    connect(sources[i],i)
loads={}
demand={5:(90.,30.),7:(100.,35.),9:(125.,50.)}
for i,(p,q) in demand.items():
    loads[i]=create(grid,'ElmLod','Load %d'%i,plini=p,qlini=q)
    connect(loads[i],i)
pv=create(grid,'ElmGenstat','PV 100 MW',sgn=100.,cosn=1.,Pmax_uc=100.,pgini=100.,qgini=0.)
pcs=create(grid,'ElmGenstat','BESS 50 MW',sgn=55.,cosn=50/55,Pmax_uc=50.,Pmin_uc=-50.,
           q_max=25/55,q_min=-25/55,pgini=-30.,qgini=0.)
connect(pv,12)
connect(pcs,12)
pv.aCategory='pv'
pcs.aCategory='stor'
battery_model=create(grid,'ElmStorage','Battery 200 MWh',storageType=0,capacity=200.,initEnergy=20.,
                     isMinEnergyLim=1,isMaxEnergyLim=1,minEnergyLim=20.,maxEnergyLim=180.)
pcs.pStorage=battery_model
battery_model.powerPlant=pcs
efficiency=create(equip,'IntEffcurve','PCS 96 pct',colPower=[0.,1.],colEfficiency=[.96,.96])
pcs.efficiencyCurveGen=efficiency
pcs.efficiencyCurveConsum=efficiency
assert pcs.cStorage==battery_model and battery_model.cpowerPlant==pcs
shunt=create(grid,'ElmShnt','C5 10 Mvar',shtype=2,ushnm=345.,ncapx=1,ncapa=1,qcapn=10.)
shunt_switch=connect(shunt,5)
shunt_switch.on_off=0
pcs.desc=['Positive active power = discharge. Negative = charge.','55 MVA PCS, 50 MW, 200 MWh. SOC 10-90%.',
          '5 min schedule uses AC to stored energy and stored energy to AC efficiencies of 96% each.']
control=create(grid,'ElmStactrl','POI 1.000 pu',i_ctrl=0,rembar=bus[11],usetp=1.,outserv=1)
pcs.c_pstac=control
edges=rows('data/branches.csv')
branch={}
breakers={}
for e in edges:
    i,j=int(e['From']),int(e['To'])
    key=e['Label']
    name={'T-grid':'T1 180 MVA','132-A':'A  30 km','132-B':'B  30 km','T-plant':'T2 125 MVA'}.get(key,key)
    r,x,b,rate=[float(e[a]) for a in ('R_pu','X_pu','B_pu','Rate_MVA')]
    if kv[i]!=kv[j]:
        typ=create(equip,'TypTr2',name,strn=rate,utrn_h=kv[i],utrn_l=kv[j],tr2cn_h='YN',tr2cn_l='YN',nt2ag=0,
                   uktr=math.hypot(r,x)*rate,pcutr=r*rate*rate*10,pfe=0.,curmg=0.)
        obj=create(grid,'ElmTr2',name,typ_id=typ)
        slots=('bushv','buslv')
    else:
        length=30. if kv[i]==132 else 1.
        zbase=kv[i]**2/100
        current=rate/math.sqrt(3)/kv[i]
        typ=create(equip,'TypLne',name+' eq',aohl_='ohl',uline=kv[i],sline=current,InomAir=current,frnom=50.,
                   rline=r*zbase/length,xline=x*zbase/length,cline=b/zbase/length*1e6/(2*math.pi*50))
        obj=create(grid,'ElmLne',name,typ_id=typ,dline=length)
        slots=('bus1','bus2')
    branch[key]=obj
    breakers[key]=[connect(obj,k,s) for k,s in zip((i,j),slots)]
def dispatch(solar,battery,load=1.,outage='',regulate=False,compensate=False,q=0.):
    assert abs(battery)<=50.00001 and abs(q)<=min(25.,math.sqrt(55**2-battery**2))+.00001
    for i,(p0,q0) in demand.items():
        loads[i].plini=p0*load
        loads[i].qlini=q0*load
    pv.pgini=solar
    pcs.pgini=battery
    pcs.qgini=q
    for i,share in [(2,163.),(3,85.)]:
        sources[i].pgini=(315*load-solar-battery)*share/320.3
    control.outserv=int(not regulate)
    shunt_switch.on_off=int(compensate)
    for key in ('132-A','132-B','4-5'):
        for sw in breakers[key]:
            sw.on_off=int(key!=outage)
def solve():
    status=ldf.Execute()
    if status or not app.IsLdfValid():
        raise RuntimeError((status,output.GetContent()[-15:]))
def export(path):
    exp=create(app.GetCurrentUser(),'ComPfdexport','Export PV BESS',g_file=str(ROOT/path),g_objects=[project])
    assert exp.Execute()==0 and (ROOT/path).is_file(),output.GetContent()[-5:]
