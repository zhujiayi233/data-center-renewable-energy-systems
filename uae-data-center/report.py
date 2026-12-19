"""Generate a standalone engineering comparison from PowerFactory outputs."""
import csv
from pathlib import Path
base=Path(__file__).resolve().parent
def read(k):
    with (base/'results'/f'{k}.csv').open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
data=read('daily')
summaries=read('day_summary')
assert len(data)==384 and len(summaries)==4
ink,coal,teal,gold,orange='#123146','#456474','#08786f','#8d6400','#bc431f'
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 580" width="1180" height="580" font-family="Segoe UI,Arial,sans-serif">','<rect width="1180" height="580" fill="#f5f9fc" rx="12"/>']
def label(x,y,txt,size=17,weight=500,color=ink,anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{txt}</text>')
def line(a,b,c,d,color,width=1):
    svg.append(f'<path d="M {a} {b} L {c} {d}" stroke="{color}" stroke-width="{width}" />')
label(37,40,'UAE   /   TWO 1 GW CAMPUSES      •      HAZE SCENARIO      /      PER CAMPUS',16,650,coal)
label(37,86,'Moving the recharge window changes the daytime peak',31,700)
colors=[orange,'#395eab',teal]
for i,txt in enumerate(['Solar surplus only','Grid top-up 15:00–18:00','Grid top-up 09:00–17:00']):
    left=40+i*335
    line(left,128,left+29,128,colors[i],5)
    label(left+39,134,txt,18,600)
for panel,key in enumerate(['Grid_A_MW','SOC_start_pct']):
    x0=87+panel*570
    maximum=[800,100][panel]
    x=lambda h:x0+h*19.5
    y=lambda v:461-248*v/maximum
    label(x0-38,184,['Grid import (MW)','State of charge (%)'][panel],21,650)
    svg.append(f'<rect x="{x(18)}" y="209" width="78" height="252" fill="#dceaf4"/>')
    for h in range(0,25,4):
        label(x(h),488,str(h).zfill(2),16,500,coal,'middle')
    for v in range(0,maximum+1,[200,20][panel]):
        label(x0-13,y(v)+5,v,16,500,coal,'end')
        line(x0,y(v),x(24),y(v),'#ccdce5')
    if panel==0:line(x(18),y(250),x(22),y(250),'#5f7188',2)
    for j,summary in enumerate(summaries[1:]):
        rows=[r for r in data if r['Profile']==summary['Profile']]
        pts=[]
        for r in rows:
            t=float(r['Hour'])
            val=float(r[key])
            end=val if not panel else float(r['SOC_end_pct'])
            pts.extend([(x(t),y(val)),(x(t+.25),y(end))])
        svg.append('<polyline fill="none" stroke="'+colors[j]+'" stroke-width="3.4" points="'+' '.join('%.1f,%.1f'%p for p in pts)+'"/>')
    label(x(12),515,'Hour of day',16,500,coal,'middle')
label(39,555,'Shaded hours mark the 18:00–22:00 peak window. One of four battery blocks is unavailable at each site.',17,500,coal)
svg.append('</svg>')
graphic=''.join(svg)
(base/'results'/'dispatch.svg').write_text(graphic,encoding='utf-8')
rows=''
for r in summaries:
    rows+='<tr><td>'+r['Profile']+'</td>'+''.join('<td>'+format(float(r[k]),'.2f')+'</td>' for k in ['SOC_at_18_pct','ImportPeak18_22_MW','Max24hImport_MW','HoursAbove250','TopupAC_MWh'])+'</tr>'
src=(base/'dashboard.html').read_text(encoding='utf-8')
(base/'report.html').write_text(src.replace('<!--graphic-->',graphic).replace('<!--rows-->',rows),encoding='utf-8')
