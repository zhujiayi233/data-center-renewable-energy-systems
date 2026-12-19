"""Single-line diagram on the standard A4 landscape page. Coordinates in the PF drawing grid."""
from model import *
U=2.1875
def graphic(o,sym,x,y,rot=0,w=1.):
    return create(dia,'IntGrf',o.loc_name,pDataObj=o,sSymNam=sym,rCenterX=x*U,rCenterY=y*U,iRot=rot,rSizeX=w)
def path(o,n,pts):
    con=create(o,'IntGrfcon','Leg '+str(n+1),iDatConNr=n)
    con.rX=[U*x for x,y in pts]+[-1.]*(20-len(pts))
    con.rY=[U*y for x,y in pts]+[-1.]*(20-len(pts))
def device(obj,sym,x,y,dy):
    step=1 if dy>0 else -1
    g=graphic(obj,sym,x,y+dy,180 if step>0 else 0)
    path(g,0,[(x,y+dy-step*2),(x,y)])
def line(key,pts,rot=0):
    mid=len(pts)//2
    o=graphic(branch[key],'d_lin',*pts[mid],rot)
    path(o,0,pts[:mid+1][::-1])
    path(o,1,pts[mid:])
def tr(key,x,y,leg1,leg2,rot=0):
    o=graphic(branch[key],'d_tr2',x,y,rot)
    path(o,0,leg1)
    path(o,1,leg2)
positions={1:(10,68,8),2:(88,44,8),3:(10,20,8),4:(32,68,16),5:(32,44,16),6:(32,20,16),
           7:(68,20,16),8:(68,44,20),9:(68,68,20),10:(114,72,24),11:(114,46,24),12:(114,22,26)}
for i,(x,y,w) in positions.items():
    graphic(bus[i],'TermStrip',x,y,w=w/12.)
for i,dy in [(1,12),(2,-12),(3,-12)]:
    device(sources[i],'d_net',*positions[i][:2],dy)
device(loads[5],'d_load',31,44,-10)
device(loads[7],'d_load',72,20,-12)
device(shunt,'d_shunt',31,44,10)
device(loads[9],'d_load',64,68,-12)
device(pv,'d_genstat',106,22,-14)
device(pcs,'d_genstat',122,22,-14)
line('G1-4',[(10,68),(10,56),(19,56),(28,56),(28,68)],90)
line('4-5',[(36,68),(36,56),(36,44)])
line('5-6',[(36,44),(36,32),(36,20)])
line('G3-6',[(10,20),(10,32),(19,32),(28,32),(28,20)],90)
line('6-7',[(36,20),(36,8),(50,8),(64,8),(64,20)],90)
line('7-8',[(72,20),(72,32),(72,44)],180)
line('8-G2',[(76,44),(76,56),(82,56),(88,56),(88,44)],90)
line('8-9',[(72,44),(72,56),(72,68)],180)
line('9-4',[(64,68),(64,80),(48,80),(32,80),(32,68)],90)
tr('T-grid',94,84,[(92,84),(76,84),(76,68)],[(96,84),(114,84),(114,72)],90)
line('132-A',[(106,72),(106,59),(106,46)])
line('132-B',[(122,72),(122,59),(122,46)])
tr('T-plant',114,34,[(114,36),(114,46)],[(114,32),(114,22)])
dia.Show()
app.Rebuild(2)
def render(filename):
    wr=app.GetFromStudyCase('ComWr')
    wr.iopt_rd='svg'
    assert wr.ExportGraphicTab(dia,str(ROOT/filename))==0
