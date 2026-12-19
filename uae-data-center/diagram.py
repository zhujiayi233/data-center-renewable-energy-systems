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

for key,(x,y,w) in positions.items():graphic(bus[key],'TermStrip',x,y,w=w/12.)
device(dev['West'],'d_net',7,83,-11)
device(dev['East'],'d_net',128,83,-11)
line('West-A',[(11,83),(18,83),(25,83)],90)
line('A-B',[(43,83),(67.5,83),(92,83)],90)
line('B-East',[(110,83),(117,83),(124,83)],90)
line('North',[(5,83),(5,92),(67.5,92),(130,92),(130,83)],90)
for s,x in centers.items():
    def vertical(k,d,a,b):
        m=(a+b)/2
        tr(s+k,x+d,m,[(x+d,m+2),(x+d,a)],[(x+d,m-2),(x+d,b)])
    for j,d in [('1',-3),('2',3)]:vertical('T'+j,d,83,57)
    for j,d in [('1',-22),('2',-9)]:vertical('S'+j,d,57,31)
    for j,d in [('1',8),('2',23)]:
        vertical('L'+j+'a',d-3,57,31)
        vertical('L'+j+'b',d+3,57,31)
        device(dev[s+'IT'+j],'d_load',x+d-3,31,-15)
        device(dev[s+'Aux'+j],'d_load',x+d+3,31,-15)
    for j,d in enumerate([-25,-18,-11,-4],1):
        device(dev[s+'B'+str(j)],'d_genstat',x+d,31,-15)
    for j,d in enumerate([-21,-14,-8],1):device(dev[s+'PV'+str(j)],'d_genstat',x+d,57,12)
    for k,d in [('GT1',8),('GT2',14),('DG',21)]:device(dev[s+k],'d_sym',x+d,57,12)
dia.Show()
app.Rebuild(2)
def render(filename):
    wr=app.GetFromStudyCase('ComWr')
    wr.iopt_rd='svg'
    assert wr.ExportGraphicTab(dia,str(ROOT/filename))==0
