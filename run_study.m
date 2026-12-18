function out = run_study(c,makePlots,folder)
% RUN_STUDY  From this directory, type: out = run_study;
% Optional: c=study_config; c.limitMW=60; out=run_study(c,true,'trial60');
if nargin<1 || isempty(c), c=study_config(); end
if nargin<2, makePlots=true; end
if nargin<3, folder=fileparts(mfilename('fullpath')); end
res=fullfile(folder,'results'); fig=fullfile(folder,'figures');
if ~isfolder(res), mkdir(res); end
if ~isfolder(fig), mkdir(fig); end
out.config=c;
out.tests=selftest(c);
g=build_grid(c);
br=array2table(g.allEdges,'VariableNames',{'From','To','R_pu','X_pu','B_pu','Rate_MVA'});
br.Label=g.labels; writetable(br,fullfile(res,'branches.csv'));
out.daily=table();
for weather=["clear","cloudy"]
    d=day_inputs(c,weather);
    for mode=["raw","capped","shift","shift_Q"]
        [T,R]=simulate_day(c,g,d,weather,mode);
        out.series.(weather).(mode)=T;
        out.daily=[out.daily;R];
        writetable(T,fullfile(res,weather+"_"+mode+".csv"));
    end
    % Same active-power schedule at the plant with and without VAr control.
    a=out.series.(weather);
    assert(max(abs(a.shift.Collector_MW-a.shift_Q.Collector_MW))<1e-8);
    assert(all(abs(a.shift.BESS_MW(a.shift.HourStart<c.evening(1)) ...
        +a.capped.Curtailed_MW(a.shift.HourStart<c.evening(1)) ...
        -a.shift.Curtailed_MW(a.shift.HourStart<c.evening(1)))<1e-7));
end
[out.n1,out.fault,out.voltage,out.caps,out.shunt]=grid_studies(c,day_inputs(c,"clear"));
writetable(out.shunt,fullfile(res,'local_shunt.csv'));
writetable(out.daily,fullfile(res,'summary.csv'));
writetable(out.n1,fullfile(res,'outages.csv'));
writetable(out.fault,fullfile(res,'fault_132kV.csv'));
writetable(out.voltage,fullfile(res,'voltage_sweep.csv'));
writetable(out.caps,fullfile(res,'limit_sweep.csv'));
out.tests.max_balance_error_MW=max([out.daily.MaxImbalance_MW;abs(out.n1.Imbalance_MW)]);
out.tests.max_day_energy_error_MWh=max(abs(out.daily.EnergyError_MWh));
save(fullfile(res,'study.mat'),'out');
f=fopen(fullfile(res,'checks.json'),'w'); assert(f>=0);
fprintf(f,'%s\n',jsonencode(out.tests,'PrettyPrint',true)); fclose(f);
disp(out.daily(:,{'Weather','Mode','Curtailed_MWh','DischargeAC_MWh','POI_MWh','Violation_min'}));
disp(out.tests);
if makePlots
    make_figures(out,fig);
    write_report(out,folder);
end
fprintf('Results in %s\n',res);
end
