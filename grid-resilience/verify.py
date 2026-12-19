"""Reopen the PFD as a new import in a fresh in-memory session and replay all cases."""
import csv,sys,os,math
from pathlib import Path
root=Path(__file__).resolve().parent
home=Path(os.environ["PF_HOME"])
sys.path.append(str(home/'Python'/('%d.%d'%sys.version_info[:2])))
dll=os.add_dll_directory(str(home))
import powerfactory
app=powerfactory.GetApplicationExt(None,None,'/inMemory /instance GridCheck')
user=app.GetCurrentUser()
imp=user.CreateObject('ComPfdimport','Read back')
imp.g_file=str(root/'GridResilience_132kV.pfd')
imp.g_target=user.CreateObject('IntFolder','PV BESS temporary verification') if user.GetContents('Grid Resilience - PV BESS 132kV.IntPrj') else user
imp.activatePrj=1
assert imp.Execute()==0,app.GetOutputWindow().GetContent()[-10:]
prj=app.GetActiveProject()
assert app.GetActiveStudyCase().loc_name.startswith('01 ')
print('Imported:',prj.loc_name,'Default case:',app.GetActiveStudyCase().loc_name)
diagram=app.GetProjectFolder('dia').GetContents('*.IntGrfnet')[0]
assert len(diagram.GetContents('*.IntGrf'))==34
cases=sorted(app.GetProjectFolder('study').GetContents('*.IntCase'),key=lambda c:c.loc_name)
with (root/'results/cases.csv').open(encoding='utf-8-sig') as f:
 refs=list(csv.DictReader(f))
assert len(cases)==len(refs)==13
for c,row in zip(cases,refs):
 if c!=app.GetActiveStudyCase(): assert c.Activate()==0
 assert c.loc_name==row['Case']==app.GetActiveScenario().loc_name
 command=app.GetFromStudyCase('ComLdf')
 assert command.Execute()==0 and app.IsLdfValid()
 terminals=app.GetCalcRelevantObjects('*.ElmTerm')
 assert len(terminals)==12
 t=next(x for x in terminals if 'POI' in x.loc_name)
 pcs=next(x for x in app.GetCalcRelevantObjects('*.ElmGenstat') if x.loc_name.startswith('BESS'))
 assert pcs.cStorage.capacity==200 and pcs.cStorage.cpowerPlant==pcs
 assert abs(pcs.efficiencyLPgen-.96)<1e-6 and abs(pcs.efficiencyLPconsum-.96)<1e-6
 tr=next(x for x in app.GetCalcRelevantObjects('*.ElmTr2') if x.loc_name.startswith('T2'))
 ls=[x for x in app.GetCalcRelevantObjects('*.ElmLne') if '30 km' in x.loc_name]
 checks={'POI_pu':t.GetAttribute('m:u'),'POI_MW':-tr.GetAttribute('m:P:bushv'),
         'BESS_MW':pcs.GetAttribute('m:P:bus1'),'PCS_Mvar':pcs.GetAttribute('m:Q:bus1'),
         'Peak132_current_pct':max(x.GetAttribute('c:loading') for x in ls if x.IsEnergized()),
         'MinV_pu':min(x.GetAttribute('m:u') for x in terminals)}
 for key,value in checks.items():
  assert math.isclose(value,float(row[key]),abs_tol=1e-5),(key,value,row[key])
 print(c.loc_name,'OK')

 assert abs(pcs.cStorage.initEnergy-float(row['StoredInit_MWh']))<1e-5
def save(name,data):
 with (root/'results'/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]))
  w.writeheader()
  w.writerows(data)
logs=[]
metrics=[]
for idx in [11,12,13]:
 c=cases[idx-1]
 if c!=app.GetActiveStudyCase(): assert c.Activate()==0
 inc=app.GetFromStudyCase('ComInc')
 sim=app.GetFromStudyCase('ComSim')
 assert inc.Execute()==0
 assert sim.Execute()==0
 res=inc.p_resvar
 res.Load()
 pv=next(x for x in app.GetCalcRelevantObjects('*.ElmGenstat') if x.loc_name.startswith('PV'))
 ac=next(x for x in terminals if '12 AC' in x.loc_name)
 a,b=sorted(ls,key=lambda x:x.loc_name)
 cols=[('POI_pu',t,'m:u'),('Collector_pu',ac,'m:u'),('B_pct',b,'c:loading'),('A_kA',a,'m:I:bus1'),('BESS_MW',pcs,'m:P:bus1'),('PCS_kA',pcs,'m:I:bus1'),('PV_MW',pv,'m:P:bus1')]
 indices=[res.FindColumn(o,k) for label,o,k in cols]
 print('rows',res.GetNumberOfRows(),indices)
 assert min(indices)>=0
 def read_value(i,j):
  code,value=res.GetValue(i,j)
  assert code==0
  return value
 line=[]
 for i in range(res.GetNumberOfRows()):
  row={'Case':idx,'Time_s':read_value(i,-1)}
  row.update({key:read_value(i,j) for (key,_,_),j in zip(cols,indices)})
  line.append(row)
 res.Release()
 logs.extend(line)
 assert line[-1]['Time_s']>=2.999 and abs(line[-1]['A_kA'])<.001
 assert abs(line[-1]['BESS_MW']-(-30 if idx==11 else 0))<.01
 assert abs(line[-1]['PV_MW']-(70 if idx==12 else 100))<.01
 assert max(r['B_pct'] for r in line)>125
 assert (line[-1]['B_pct']>100)==(idx==13)
 above=sum(y['Time_s']-x['Time_s'] for x,y in zip(line,line[1:]) if x['B_pct']>100)
 rec=dict(Case=idx,PeakB_pct=max(z['B_pct'] for z in line),EndB_pct=line[-1]['B_pct'],Above100_s=above,
          MinPOI_pu=min(z['POI_pu'] for z in line),EndPV_MW=line[-1]['PV_MW'],EndBESS_MW=line[-1]['BESS_MW'],
          PeakPCS_Ipu=max(z['PCS_kA'] for z in line)*math.sqrt(3)*33/55)
 print(rec)
 metrics.append(rec)
 app.ResetCalculation()
save('rms.csv',logs)
save('rms_summary.csv',metrics)
print('13/13 load flows and 3/3 RMS simulations verified.',powerfactory.__version__)
