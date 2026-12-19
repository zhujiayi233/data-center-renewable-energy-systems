"""Read the exported PFD in an independent PowerFactory session."""
import csv,sys,os,math
from pathlib import Path
root=Path(__file__).resolve().parent
home=Path(os.environ["PF_HOME"])
sys.path.append(str(home/'Python'/('%d.%d'%sys.version_info[:2])))
dll=os.add_dll_directory(str(home))
import powerfactory
app=powerfactory.GetApplicationExt(None,None,'/inMemory /instance UAEverification')
user=app.GetCurrentUser()
imp=user.CreateObject('ComPfdimport','Read back')
imp.g_file=str(root/'Data_Center_Grid_System_for_UAE.pfd')
imp.g_target=user.CreateObject('IntFolder','UAE temporary verification')
imp.activatePrj=1
assert imp.Execute()==0,app.GetOutputWindow().GetContent()[-10:]
prj=app.GetActiveProject()
assert prj.loc_name=='Data Center Grid System for UAE'
assert app.GetActiveStudyCase().loc_name.startswith('01 ')
print('Imported:',prj.loc_name,'Default:',app.GetActiveStudyCase().loc_name)
diagram=app.GetProjectFolder('dia').GetContents('*.IntGrfnet')[0]
grid=app.GetProjectFolder('netdat').GetContents('*.ElmNet')[0]
cases=sorted(app.GetProjectFolder('study').GetContents('*.IntCase'),key=lambda c:c.loc_name)
with (root/'results/cases.csv').open(encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f))
assert len(cases)==len(rows)==15
for cls,num in [('ElmTerm',12),('ElmTr2',16),('ElmLne',4),('ElmSym',6),('ElmGenstat',14),('ElmLod',8),('ElmXnet',2),('ElmStorage',8)]:
    assert len(grid.GetContents('*.'+cls))==num,cls
assert len(diagram.GetContents('*.IntGrf'))==62
def get(o,var='m:P:bus1'):
    return o.GetAttribute(var) if o.IsEnergized() else 0.
def check(key,val):
    assert math.isclose(float(r[key]),val,abs_tol=.0002),(key,val,r[key])
for i,(c,r) in enumerate(zip(cases,rows),1):
    if c!=app.GetActiveStudyCase():assert c.Activate()==0
    assert c.loc_name==app.GetActiveScenario().loc_name==r['Case']
    cmd=app.GetFromStudyCase('ComLdf')
    assert cmd.Execute()==0 and app.IsLdfValid() and cmd.iopt_lim
    v=[get(o,'m:u') for o in grid.GetContents('*.ElmTerm')]
    check('MinV_pu',min(v))
    check('MaxV_pu',max(v))
    elements=grid.GetContents('*.ElmLne')+grid.GetContents('*.ElmTr2')
    check('MaxBranch_pct',max(get(o,'c:loading') for o in elements))
    for s in 'AB':
        def group(cls,part):
            return [o for o in grid.GetContents('*.'+cls) if o.loc_name.startswith(s+part)]
        check(s+'_DC_MW',sum(get(o) for o in group('ElmLod',' ')))
        check(s+'_Import_MW',sum(get(o,'m:P:bushv') for o in group('ElmTr2','T')))
        check(s+'_PV_MW',sum(get(o) for o in group('ElmGenstat',' PV')))
        bs=group('ElmGenstat',' B')
        assert len(bs)==4 and all(o.cStorage.capacity==600 and o.sgn==220 for o in bs)
        check(s+'_OnlineBESS',sum(o.IsEnergized() for o in bs))
        check(s+'_InitSOC_pct',bs[0].cStorage.initEnergy/6)
        check(s+'_BESS_MW',sum(get(o) for o in bs))
        for name,label in [('GT1','GT1'),('GT2','GT2'),('DG','Diesel')]:
            o=group('ElmSym',' '+name)[0]
            check(s+'_'+label+'_MW',get(o))
            if name!='DG':check(s+'_'+label+'_Mvar',get(o,'m:Q:bus1'))
    assert r['Flags']==('AGT1' if i==14 else 'A_EXPORT|B_EXPORT' if i==15 else 'OK')
    print(c.loc_name,'verified',r['Flags'])
print('15/15 cases reproduced. 13 within study limits and 2 intentional violations.',powerfactory.__version__)
