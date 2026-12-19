"""Rebuild the comparison figure and the offline bilingual explorer from verified CSV files."""
import csv,json
from pathlib import Path
out=Path(__file__).resolve().parent/'results'
def read(key):
    with (out/(key+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
rms=read('rms')
time=read('chronology')
scan=read('screen')
modes=['Noon','Charge','Full','Evening','Night']
n1=[[row for row in scan if row['Mode']==mode and row['Outage']!='Intact'] for mode in modes]
counts=[sum(r['Status']=='OK' for r in rows) for rows in n1]
assert counts==[5,7,7,5,8]
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="485" viewBox="0 0 1200 485" font-family="Segoe UI,Arial,sans-serif" fill="#122f46">','<rect width="1200" height="485" fill="#f6f9fc" rx="16"/>']
def label(x,y,s,sz=17,c='#193851',anchor='start',w=500):
    svg.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}" text-anchor="{anchor}" font-weight="{w}">{s}</text>')
def line(x,y,x1,y1,c,width=1,dash=''):
    svg.append(f'<line x1="{x}" x2="{x1}" y1="{y}" y2="{y1}" stroke="{c}" stroke-width="{width}" stroke-dasharray="{dash or "none"}"/>')
sea,red,slate='#00796f','#c14425','#50647b'
label(36,39,'132 kV   /   CIRCUIT B CURRENT LOADING   ·   % OF RATING',17,slate,w=650)
for j,(heading,axis,stop,remedy) in enumerate([('After circuit A opens','Time (s)',3,'Charge or curtail'),('When the battery reaches 90% SOC','Time (min)',120,'Coordinated handoff')]):
    x0=80+585*j
    label(x0-44,86,heading,25,w=700)
    def xx(t):return x0+485*t/stop
    def yy(v):return 375-(v-60)*3.38
    for y in [60,80,100,120,130]:
        line(x0,yy(y),xx(stop),yy(y),'#879bb2' if y==100 else '#dae3ed',1.6 if y==100 else 1,'6 5' if y==100 else '')
        label(x0-11,yy(y)+5,y,15,slate,'end')
    for k in range(7):
        label(xx(stop*k/6),402,('%g'%(stop*k/6)),15,slate,'middle')
    label(x0+242,433,axis,16,slate,'middle')
    def path(points,c):
        coords=' '.join('%.2f,%.2f'%(xx(t),yy(y)) for t,y in points)
        svg.append(f'<polyline points="{coords}" fill="none" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>')
    for k,col in enumerate([red,sea]):
        if j==0:
            pts=[(float(r['Time_s']),float(r['B_pct'])) for r in rms if r['Case']==['13','11'][k]]
        else:
            pts=[]
            for r in time:
                if r['Initial_pct']=='80' and r['Policy']==['Stop','Handoff'][k]:
                    t,d,y=map(float,[r['Time_s'],r['Duration_s'],r['B_pct']])
                    pts.extend([(t/60,y),((t+d)/60,y)])
        path(pts,col)
    label(xx(.98 if j==0 else 40),118,'Trip at 1.0 s' if j==0 else '41 min 40 s',15,slate,'end',600)
    label(xx(stop)-3,yy(127)-12,'127.8%' if not j else '127.2%',18,red,'end',650)
    label(xx(stop)-3,yy(88)-11,'88.0%' if not j else '87.8%',18,sea,'end',650)
    for k,txt in enumerate([remedy,'No response' if j==0 else 'Stop only']):
        a=x0+215*k
        line(a,460,a+22,460,[sea,red][k],4)
        label(a+31,465,txt,16)
svg.append('</svg>')
figure=''.join(svg)
(out/'response.svg').write_text(figure,encoding='utf-8')
template=Path(__file__).with_name('explorer.html').read_text(encoding='utf-8')
(out.parent/'report.html').write_text(template.replace('<!--FIGURE-->',figure).replace('/*RESULTS*/',json.dumps(n1)),encoding='utf-8')
print('Passed per mode:',counts)
