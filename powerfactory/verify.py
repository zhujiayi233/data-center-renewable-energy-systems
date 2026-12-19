"""Reopen the PFD as a new import in a fresh in-memory session and replay all cases."""
import csv,sys,os,math
from pathlib import Path
root=Path(__file__).resolve().parent
if not os.getenv("PF_HOME"):
    raise SystemExit("Set PF_HOME to the PowerFactory installation directory containing PowerFactory.exe.")
home=Path(os.environ["PF_HOME"])
sys.path.append(str(home/'Python'/('%d.%d'%sys.version_info[:2])))
dll=os.add_dll_directory(str(home))
import powerfactory
app=powerfactory.GetApplicationExt(None,None,'/inMemory /instance BESSverify')
user=app.GetCurrentUser()
imp=user.CreateObject('ComPfdimport','Read back')
imp.g_file=str(root/'PV100_BESS50_200_132kV.pfd')
imp.g_target=user.CreateObject('IntFolder','PV BESS temporary verification') if user.GetContents('PV100 BESS50-200 - 132kV.IntPrj') else user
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
assert len(cases)==len(refs)==12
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
print('12 of 12 cases verified in PowerFactory',powerfactory.__version__)
