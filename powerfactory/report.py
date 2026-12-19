"""Write an offline Chinese result viewer from PowerFactory outputs."""
import base64,csv
from pathlib import Path
root=Path(__file__).resolve().parent
def read(name):
    with (root/'results'/(name+'.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
cases=read('cases')
summary=read('sunny_summary')
samples=read('sunny_5min')
labels=['正午充电','光伏满发','光伏限发','晚峰满功率放电','低谷电网充电','A 退出，光伏满发','A 退出，储能充电','B 退出，储能充电','充电并调压','A 退出，充电并调压','4–5 退出，储能调压','4–5 退出，再投 C5']
def table():
    out=''
    for i,(label,r) in enumerate(zip(labels,cases),1):
        out+=f'<tr><td>{i:02d}　{label}</td>'
        for k,n in [('PV_MW',0),('BESS_MW',0),('POI_MW',2),('PCS_Mvar',2),('POI_pu',4),('MinV_pu',4),('Peak132_current_pct',1),('Peak132_MVA_pct',1)]:
            v=float(r[k])
            warn=(k=='MinV_pu' and v<.95) or (k.startswith('Peak') and v>100)
            if abs(v)<1e-7:v=0
            out+=f'<td class="{"warn" if warn else ""}">{v:.{n}f}</td>'
        out+='</tr>'
    return out
def chart():
    colors=['#cc7814','#13796f','#2753ac','#753b8d']
    data=[s for s in samples if s['Mode']=='shift']
    assert len(data)==288
    out='<svg role="img" aria-label="晴天光伏、储能、并网点有功及电池电量分时图" viewBox="0 0 990 390" xmlns="http://www.w3.org/2000/svg">'
    out+='<rect x="742" y="8" width="152" height="344" fill="#edf6f5"/>'
    for y,v in [(24,100),(72,70),(120,40),(184,0),(232,-30),(280,90),(320,50),(360,10)]:
        out+=f'<path d="M58 {y}h912" stroke="#d7dfdf" fill="none"/><text x="48" y="{y+5}" text-anchor="end">{v}</text>'
    for h in [0,3,6,9,12,15,18,22,24]:
        x=58+h*38
        out+=f'<text x="{x}" y="385" text-anchor="middle">{h:02d}:00</text><path d="M{x} 10V360" stroke="#dce5e6" stroke-dasharray="3 5"/>'
    for j,k in enumerate(['PV_available_MW','POI_MW','BESS_MW','SOC_end_pct']):
        vals=[float(r[k]) for r in data]
        if j==3:
            pts=' '.join(f'{58+i*912/288:.2f},{370-v:.2f}' for i,v in enumerate([10]+vals))
        else:
            pts=' '.join(f'{58+(i+n)*912/288:.2f},{184-v*1.6:.2f}' for i,v in enumerate(vals) for n in (0,1))
        out+=f'<polyline fill="none" stroke="{colors[j]}" stroke-width="2.6" points="{pts}"/>'
    return out+'<text x="58" y="265">SOC (%)</text><text x="818" y="30" text-anchor="middle">晚间放电</text></svg>'
def diagrams():
    block=''
    for n,title in [('01','正午充电'),('06','单回过载'),('10','充电及调压'),('12','母线补偿')]:
        b=base64.b64encode((root/'results'/f'SLD_{n}.svg').read_bytes()).decode()
        block+=f'<input type="radio" name="case" id="s{n}" {"checked" if n=="01" else ""}><label for="s{n}">{n}　{title}</label>'
        block+=f'<figure><img alt="{title}单线图" src="data:image/svg+xml;base64,{b}"/></figure>'
    return block
delta=float(summary[1]['POI_MWh'])-float(summary[0]['POI_MWh'])
daily=''.join('<tr><td>'+label+'</td>'+''.join(f'<td>{float(r[k]):.{n}f}</td>' for k,n in
    [('Curtailed_MWh',2),('Charge_MWh',2),('Discharge_MWh',2),('POI_MWh',2),('MaxSOC_pct',1),('Min_POI_pu',4),('Max_POI_pu',4)])+'</tr>'
    for r,label in zip(summary,['仅限发','充放电移峰','移峰并调压']))
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>光储并网研究 · 132 kV</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f6f6;color:#172e3e;font:16px/1.8 "Segoe UI","Microsoft YaHei",sans-serif;font-variant-numeric:tabular-nums}
main{margin:auto;max-width:1200px;background:white;padding:5% 5% 54px;border-top:8px solid #12796f}
header{color:#136f67;letter-spacing:1.8px;font-size:13px;font-weight:700}
h1,h2{line-height:1.4;letter-spacing:-.4px}h1{font-size:clamp(25px,4vw,42px);margin:10px 0 12px}h2{margin:34px 0 14px;font-size:23px;padding-top:25px;border-top:1px solid #c7d4d7}
p{margin:10px 0 16px}b{color:#086b61}small,footer{font-size:14px;display:block;color:#4c626f;margin:14px 0}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;white-space:nowrap;text-align:right;font-size:14px}
td,th{padding:9px 10px;border-bottom:1px solid #e2e9ea}th{background:#edf3f4;color:#304a5a;font-weight:600}
td:first-child,th:first-child{text-align:left;position:sticky;left:0;background:#f5f8f8}
.warn{background:#fce9de;color:#aa3913;font-weight:700}svg{display:block;margin:8px 0;width:100%;fill:#4b6170;font:14px "Segoe UI","Microsoft Yahei",sans-serif}
.tabs{display:flex;flex-wrap:wrap;gap:6px}.tabs input{position:absolute;opacity:0;pointer-events:none}
label{font-size:14px;cursor:pointer;border:1px solid #bbcacc;padding:6px 14px;color:#264557;border-radius:5px}
input:focus-visible+label{outline:2px solid #1656ba}input:checked+label{background:#0d7067;color:white;border-color:#0d7067}
figure{display:none;order:5;margin:10px 0 0;width:100%;overflow:auto}input:checked+label+figure{display:block}img{display:block;width:100%;min-width:870px;aspect-ratio:1753/1240}
.legend{display:flex;gap:18px;flex-wrap:wrap;font-size:14px;font-weight:600}footer{border-top:1px solid #d8e1e3;padding-top:20px}
@media(max-width:680px){body{font-size:15px}main{padding:6% 4%}table{font-size:13px}svg{min-width:710px}}
@media print{main{padding:0}body{background:white;font-size:12px}td,th{font-size:10px;padding:4px}img{min-width:0}figure,table,svg{break-inside:avoid}h2{break-after:avoid}.tabs label{display:none}input:checked+label{display:block}}
</style><main>
<header>POWERFACTORY 2024　 /　 132 kV　 /　 平衡交流潮流</header>
<h1>100 MW 光伏与 50 MW / 200 MWh 储能并网研究</h1>
<p>在本算例中，一回 132 kV 线路退出后，正午光伏满发会使另一回线路过载。储能充电 30 MW 后，剩余线路的电流负载率从 <strong>127.2%</strong> 降至 <b>87.8%</b>。同样的送出限制下，储能还能把原本需要限发的光伏电量移到晚间，合成晴天的并网点净上网电量增加约 <b>DELTA MWh</b>。</p>
<h2>01　单线图与复算方法</h2>
<p>在 PowerFactory 左侧 <strong>Study Cases</strong> 右键点击对应工况，选择 <strong>Activate</strong>，确认编号加粗后打开 <strong>Load Flow Calculation</strong>，点击 <strong>Execute</strong>。每个研究工况已关联同名运行场景。下图可切换四个代表工况，显示计算时的原始结果。</p>
<div class="tabs">DIAGRAMS</div>
<small>右侧从上至下为电网侧 132 kV 母线、双回送出线、11 号并网点（POI）、125 MVA 主变和 33 kV 集电母线。母线结果框依次为 kV、pu、相角。线路旁百分数表示电流负载率。灰色支路表示未投入。光伏出力达到额定值时图中也可能显示红色，应根据数值判断越限。</small>
<h2>02　12 个独立工况</h2>
<div class="scroll"><table><thead><tr><th>编号与工况</th><th>光伏<br>MW</th><th>储能<br>MW</th><th>并网<br>MW</th><th>储能无功<br>MVAr</th><th>并网电压<br>pu</th><th>最低电压<br>pu</th><th>线路电流<br>%</th><th>线路容量<br>%</th></tr></thead><tbody>CASES</tbody></table></div>
<small>储能负值为充电，正值为放电。并网功率在主变高压侧计量，正值为送出。后两列取两回 132 kV 线路的最大值，分别按 PowerFactory 电流负载率、两端最大视在功率与 80 MVA 的比值计算。标色条件为最低电压低于 0.95 pu 或线路占比超过 100%。</small>
<p><b>01 与 03</b>　储能吸收 30 MW 与光伏限发 30 MW 的送出功率相同。70 MW 限额位于集电侧，扣除主变损耗后，POI 实际送出 69.80 MW。04 和 05 是独立的额定功率测试，均假定电池有足够的可用电量或充电空间。</p>
<p><b>06、07 与 10</b>　A 回线退出后，先充电消除过载，再投入站级电压控制。储能提供约 1.99 MVAr，把 POI 电压从 0.9953 pu 调到 1.0000 pu。电池已满或不可用时，需要限发等备用措施。</p>
<p><b>11 与 12</b>　上级 4–5 支路退出时，尽管 POI 保持 1.0000 pu，5 号母线仍降到 0.9330 pu。投入当地额定 10 MVAr 的并联电容器 C5 后升至 0.9578 pu。这是单一工况下的补偿试算。</p>
<h2>03　晴天移峰与电量平衡</h2>
<div class="legend"><span style="color:#a76109">● 可用光伏 MW</span><span style="color:#13796f">● 并网点有功 MW</span><span style="color:#2753ac">● 储能有功 MW</span><span style="color:#753b8d">● 电池荷电状态 %</span></div>
<div class="scroll">CHART</div>
<p>上图为移峰方案。储能仅吸收集电侧超出 70 MW 的光伏，18:00 至 22:00 以约 29.03 MW 放电。按充、放电效率各 96% 计算，荷电状态从 10% 升至 70.5%，日末回到 10%。</p>
<div class="scroll"><table><thead><tr><th>晴天方案</th><th>弃光<br>MWh</th><th>充入<br>MWh</th><th>放出<br>MWh</th><th>净上网<br>MWh</th><th>最高 SOC<br>%</th><th>POI 最低<br>pu</th><th>POI 最高<br>pu</th></tr></thead><tbody>DAILY</tbody></table></div>
<small>共 3 × 288 个五分钟时段。Python 负责调度和能量平衡，PowerFactory 逐点求解交流潮流。原 MATLAB 文件中 22:00 仍有放电，本研究按整数时段取 18:00 至 21:55 共 48 个起点。原数据未改动。</small>
<footer>沿用本地 pv-bess-grid 的扩展九节点网络和合成晴天输入。12 个母线、13 条支路，50 Hz。双回线路各 30 km，PCS 55 MVA，计算中校核 ±25 MVAr 及视在功率边界。12 个工况均经 PFD 回读复算，其中 9 个与 MATLAB 同条件对照。仅检查表中列出的单支路退出情形。未模拟故障穿越、保护动作或暂态稳定，结果限于学习和方案初筛，不能据此判定实际并网合规。</footer></main></html>"""
for marker,val in [('DIAGRAMS',diagrams()),('CASES',table()),('DAILY',daily),('CHART',chart()),('DELTA',f'{delta:.1f}')]:
    page=page.replace(marker,val)
(root/'report.html').write_text(page,encoding='utf-8')
