"""Candidate sizing, synthetic 24 h AC runs and outage tests, one unavailable block per campus."""
from build import evaluate
from model import *
required=270*4+510*.25
candidates=[]
for n,unit_mwh in [(3,600),(4,500),(4,600),(5,500),(5,600)]:
    power=(n-1)*200
    energy=(n-1)*unit_mwh*.9*.8*.96
    candidates.append(dict(Blocks=n,Block_MWh=unit_mwh,Installed_MW=n*200,Installed_MWh=n*unit_mwh,
                      Firm_MW=power,Delivered_MWh=energy,Margin_MWh=energy-required,
                      Pass=int(power>=510 and energy>=required)))
save('sizing.csv',candidates)
assert [r['Pass'] for r in candidates]==[0,0,1,1,1]
cap=3*600*.9
floor=cap*.1
ceiling=cap*.9
reserve=510*.25/.96
initial=ceiling-270*4/.96
assert initial>=floor+reserve
days=[]
summary=[]
for day in ('Clear','Haze','Late top-up','Early top-up'):
    stored=initial
    for i in range(96):
        hour=(i+.5)/4
        available=900*max(0.,math.sin(math.pi*(hour-6)/12))*(1. if day=='Clear' else .65)
        potential=max(0.,available-500)
        charge=min(600.,potential,max(0.,ceiling-stored)*4/.96)
        # If the day is hazy, reserve a 3 h window before the evening peak for grid top-up.
        if day=='Late top-up' and 15<=hour<18:
            charge=max(charge,min(600.,max(0.,ceiling-stored)/(18-i/4)/.96))
        if day=='Early top-up' and 9<=hour<17:
            charge=max(charge,min(600.,max(0.,ceiling-stored)/(17-i/4)/.96))
        discharge=min(270.,max(0.,stored-floor-reserve)*.96*4) if 18<=hour<22 else 0.
        pv=min(available,500.+charge)
        start=stored
        stored+=.25*(charge*.96-discharge/.96)
        assert floor+reserve-1e-6<=stored<=ceiling+1.e-6
        configure(pv=pv,pcs=discharge-charge,outages=['AB4','BB4'],soc=start/cap*100)
        point=evaluate(day)
        days.append(dict(Profile=day,Hour=i/4,PV_available_MW=available,PV_MW=pv,Cut_MW=available-pv,
                 BESS_MW=discharge-charge,SOC_start_pct=100*start/cap,SOC_end_pct=100*stored/cap,
                 Charge_from_grid_MW=max(0.,charge-potential),Grid_A_MW=point['A_Import_MW'],Grid_B_MW=point['B_Import_MW'],
                 MinV_pu=point['MinV_pu'],MaxV_pu=point['MaxV_pu'],BranchMax_pct=point['MaxBranch_pct'],Flags=point['Flags']))
    block=days[-96:]
    peak=block[72:88]
    row=dict(Profile=day,SOC_at_18_pct=peak[0]['SOC_start_pct'],SOC_at_22_pct=peak[-1]['SOC_end_pct'],
             ImportPeak18_22_MW=max(r['Grid_A_MW'] for r in peak),HoursAbove250=sum(r['Grid_A_MW']>250 for r in peak)*.25,
             Max24hImport_MW=max(r['Grid_A_MW'] for r in block),DayImport_MWh=sum(r['Grid_A_MW'] for r in block)*.25,TopupAC_MWh=.25*sum(r['Charge_from_grid_MW'] for r in block),
             Cut_MWh=.25*sum(r['Cut_MW'] for r in block),MinV_pu=min(r['MinV_pu'] for r in block),
             MaxBranch_pct=max(r['BranchMax_pct'] for r in block),FlaggedIntervals=sum(r['Flags']!='OK' for r in block))
    print(row)
    summary.append(row)
save('daily.csv',days)
save('day_summary.csv',summary)
scan=[]
for k in branch:
    configure(pv=0,pcs=270,outages=[k])
    r=evaluate(k)
    scan.append(r)
save('branches.csv',scan)
print('branches',len(scan),[(r['Case'],r['Flags']) for r in scan if r['Flags']!='OK'])
# Independently solve the minimum symmetric discharge to achieve the study import cap at night.
lo,hi=0.,270.
for _ in range(19):
    mid=(lo+hi)/2
    configure(pv=0,pcs=mid,outages=['AB4','BB4'])
    point=evaluate('search')
    if max(point['A_Import_MW'],point['B_Import_MW'])>250:lo=mid
    else:hi=mid
print('Min discharge to keep both imports at or below 250 MW:',round(hi,3))
print('Delivered margin',cap*.8*.96-required,'MWh, reserve minutes at 510 MW after peak:',(initial-floor)*.96/510*60)
