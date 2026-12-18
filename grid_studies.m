function [N,F,U,X,H] = grid_studies(c,clearDay)
% GRID_STUDIES  Static peak-solar contingencies, simplified fault levels,
% load sensitivity and daily collector-limit sensitivity.
g0=build_grid(c);
s=schedule_bess(c,clearDay,"shift");
[~,noon]=min(abs(clearDay.hour+clearDay.dt/2-12));
pAvail=clearDay.pv(noon);
% At load factor 1.0, isolate dispatch effects from voltage support.
p=[pAvail min(c.limitMW,pAvail) s.p(noon) s.p(noon)];
b=[0 0 s.b(noon) s.b(noon)];
modes=["raw","capped","shift","shift_Q"];
N=table(); F=table();
for outage=0:numel(g0.labels)
    g=build_grid(c,outage);
    label="intact";
    if outage>0, label=g.labels(outage); end
    for j=1:length(modes)
        r=regulated_flow(c,g,1,p(j),b(j),j==4);
        [~,vbus]=min(r.vm,[],'omitnan');
        linePct=max(r.pct([11 12]),[],'omitnan');
        ok = r.voltOK && r.maxPct<=100+1e-6 && r.genOK && g.connected;
        row=table(label,modes(j),g.connected,p(j),r.plantMW,r.poiMW, ...
            r.plantQ,r.vm(11),vbus,r.vmin,r.vmax,linePct,r.maxPct,r.worst, ...
            r.genOK,r.voltOK,ok,r.balanceMW,r.residual, ...
            'VariableNames',{'Outage','Mode','PlantOnline','Scheduled_MW', ...
            'DeliveredAtCollector_MW','POI_MW','PCS_MVAr','POI_pu','MinVBus','MinV_pu', ...
            'MaxV_pu','Max132Line_pct','MaxBranch_pct','WorstBranch','GenWithinLimits', ...
            'VoltageWithinBand','ScreenOK','Imbalance_MW','Residual_pu'});
        N=[N;row]; %#ok<AGROW>
    end
    % Grid-only three-phase fault, nominal voltage: no line charging,
    % loads, pre-fault current, shunt sources or inverter current contribution.
    if ismember(outage,[0 11 12])
        for scale=c.sourceXFactors
            Y=g.Yseries;
            ix=1:numel(g.gens);
            Y(ix,ix)=Y(ix,ix)+diag(1./(1i*c.genXd(g.gens)*scale));
            rhs=zeros(length(g.bus),1); i=find(g.bus==11); rhs(i)=1;
            dv=Y\rhs; z=dv(i);
            scMVA=g.base/abs(z);
            f=table(label,scale,real(z),imag(z),scMVA,scMVA/(sqrt(3)*g.kV(11)), ...
              'VariableNames',{'Outage','Xd_multiplier','Rth_pu','Xth_pu','Fault_MVA','Fault_kA'});
            F=[F;f]; %#ok<AGROW>
        end
    end
end
assert(max(abs(N.Imbalance_MW))<1e-5 && max(N.Residual_pu)<c.pfTolerance);
% Static P-V sensitivity, NOT a voltage-collapse or transient stability margin.
A=zeros(length(c.loadSweep),11);
for k=1:length(c.loadSweep)
    f=c.loadSweep(k);
    a=ac_flow(c,g0,f,p(3),0);
    t=regulated_flow(c,g0,f,p(4),b(4),true);
    A(k,:)=[f 315*f a.vm(11) t.vm(11) a.vmin t.vmin t.plantQ ...
        a.maxPct t.maxPct a.genOK t.genOK];
end
U=array2table(A,'VariableNames',{'LoadFactor','SystemDemand_MW','POI_noQ_pu', ...
    'POI_Q_pu','MinV_noQ_pu','MinV_Q_pu','PCS_MVAr','MaxBranch_noQ_pct', ...
    'MaxBranch_Q_pct','GenOK_noQ','GenOK_Q'});
X=table();
for limit=c.capSweep'
    cfg=c; cfg.limitMW=limit;
    a=schedule_bess(cfg,clearDay,"capped"); t=schedule_bess(cfg,clearDay,"shift");
    row=table(limit,a.curtail,t.curtail,t.discharged,max(t.soc),t.net-a.net, ...
        'VariableNames',{'Limit_MW','CurtailPV_MWh','CurtailBESS_MWh','DischargeAC_MWh', ...
        'MaxSOC_pct','AdditionalCollector_MWh'});
    X=[X;row]; %#ok<AGROW>
end
% Compare remote PCS voltage control with a local fixed shunt. Q = B|V|^2.
% Apply only in this sweep, so the main N-1 screen remains uncompensated at bus 5.
H=table();
for rating=c.shuntSweep'
    weak=build_grid(c,2); light=g0;
    weak.Y(5,5)=weak.Y(5,5)+1i*rating/weak.base;
    light.Y(5,5)=light.Y(5,5)+1i*rating/light.base;
    f=regulated_flow(c,weak,1,p(4),b(4),true);
    l=regulated_flow(c,light,0.82,0,0,true);
    row=table(rating,rating*f.vm(5)^2,f.vm(5),f.vmin,f.vmax,l.vm(5),l.vmax, ...
        f.voltOK && l.voltOK,'VariableNames',{'ShuntRating_MVAr','Injected_MVAr', ...
        'Bus5_outage_pu','MinV_outage_pu','MaxV_outage_pu','Bus5_light_pu', ...
        'MaxV_light_pu','BothVoltagesInBand'});
    H=[H;row]; %#ok<AGROW>
end
end
