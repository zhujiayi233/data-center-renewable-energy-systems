function make_figures(o,folder,showPlots)
% MAKE_FIGURES  Replot saved results without re-solving:
% load results/study.mat out; make_figures(out,'figures')
if nargin<3, showPlots=usejava('desktop') && ~batchStartupOptionUsed; end
if ~isfolder(folder), mkdir(folder); end
c=o.config; teal=[.015 .46 .42]; navy=[.085 .18 .33];
blue=[.18 .39 .78]; gold=[.86 .48 .065]; red=[.77 .22 .19];
f=canvas(1180,790);
if ~showPlots, clean=onCleanup(@() close(f)); end
L=tiledlayout(f,3,2,'TileSpacing','compact','Padding','compact');
title(L,sprintf('Daily operation  /  %.0f MW PV  +  %.0f MW, %.0f MWh battery', ...
    c.pvMW,c.bessMW,c.bessMWh),'Color',navy,'FontSize',18);
days=["clear","cloudy"]; hdr=["Clear sky","Passing clouds"];
for k=1:2
    D=o.series.(days(k)); t=D.shift.HourStart;
    stamp=[t;24];
    a=nexttile(L,k); hold(a,'on');
    h1=plot(a,t,D.raw.PVavailable_MW,'Color',gold,'LineWidth',2.4);
    h2=stairs(a,stamp,[D.shift.Collector_MW;D.shift.Collector_MW(end)],'Color',teal,'LineWidth',2.2);
    h3=yline(a,c.limitMW,'--','Color',navy,'LineWidth',1.1);
    legend(a,[h1 h2 h3],{'Available PV','Net export','Limit'}, ...
        'Box','off','Location','north','Orientation','horizontal','FontSize',10);
    ylim(a,[-3 1.32*max(c.pvMW,c.limitMW)]);
    dailyStyle(a,hdr(k)+"   /   33 kV collector",'MW');
    a=nexttile(L,2+k); hold(a,'on');
    p=D.shift.BESS_MW;
    edge=reshape([stamp(1:end-1) stamp(2:end)]',[],1);
    p2=repelem(p,2);
    area(a,edge,max(0,p2),'FaceColor',teal,'EdgeColor','none','FaceAlpha',.9);
    area(a,edge,min(0,p2),'FaceColor',blue,'EdgeColor','none','FaceAlpha',.88);
    yline(a,0,'-','Color',navy);
    ylim(a,[-1 1]*max(5,c.bessMW)*1.1);
    title2=sprintf('Charge %.1f MWh    /    Discharge %.1f MWh', ...
      sum(max(-p,0))*c.dtMin/60,sum(max(p,0))*c.dtMin/60);
    dailyStyle(a,title2,'Battery MW');
    a=nexttile(L,4+k); hold(a,'on');
    soc=[D.shift.SOCstart_pct;D.shift.SOCend_pct(end)];
    plot(a,stamp,soc,'LineWidth',2.3,'Color',blue);
    yline(a,100*c.socMax,'--','Color',red);
    yline(a,100*c.socMin,':','Color',navy);
    ylim(a,[0 100]); yticks(a,[0 25 50 75 100]);
    dailyStyle(a,sprintf('Stored energy    /    peak SOC %.1f%%',max(soc)),'SOC (%)');
    xlabel(a,'Local hour');
end
exportgraphics(f,fullfile(folder,'dispatch.png'),'Resolution',145);
if showPlots, set(f,'Name','PV and BESS | Daily operation','Visible','on'); end
clear clean
f=canvas(1160,740);
if ~showPlots, clean=onCleanup(@() close(f)); end
L=tiledlayout(f,2,2,'TileSpacing','compact','Padding','compact');
title(L,'Grid response  /  single outages and voltage support','Color',navy,'FontSize',18);
N=o.n1; sel=["intact","132-A"]; modes=["raw","capped","shift_Q"];
line=zeros(2,3);
for i=1:2
    for j=1:3
        line(i,j)=N.Max132Line_pct(N.Mode==modes(j) & N.Outage==sel(i));
    end
end
a=nexttile(L); hold(a,'on'); bb=bar(a,line,'EdgeColor','none');
bb(1).FaceColor=gold; bb(2).FaceColor=blue; bb(3).FaceColor=teal;
yline(a,100,'--','Color',red,'LineWidth',1.2);
xticks(a,1:2); xticklabels(a,{'Both circuits','One circuit out'});
ylim(a,[0 max([130;line(:)])*1.28]);
legend(a,bb,{'Unrestricted','Cap only','BESS + Q'},'Location','north','Orientation','horizontal','Box','off');
style(a,'Most loaded 132 kV circuit','MVA rating (%)');
a=nexttile(L); hold(a,'on'); U=o.voltage;
h1=plot(a,U.SystemDemand_MW,U.POI_noQ_pu,'Color',gold,'LineWidth',2.2);
h2=plot(a,U.SystemDemand_MW,U.POI_Q_pu,'Color',teal,'LineWidth',2.2);
yline(a,c.voltageBand(1),'--','Color',red);
xlim(a,[min(U.SystemDemand_MW) max(U.SystemDemand_MW)]);
xlabel(a,'Grid demand (MW)');
legend(a,[h1 h2],{'No reactive support','PCS regulation'},'Box','off','Location','west');
style(a,'132 kV POI under increasing load','Voltage (pu)');
a=nexttile(L); hold(a,'on');
n=N(N.Mode=="shift" & N.PlantOnline,:); q=N(N.Mode=="shift_Q" & N.PlantOnline,:);
x=1:height(n);
h1=plot(a,x,n.MinV_pu,'o-','LineWidth',1.4,'MarkerFaceColor',gold,'Color',gold);
h2=plot(a,x,q.MinV_pu,'o-','LineWidth',1.4,'MarkerFaceColor',teal,'Color',teal);
yline(a,c.voltageBand(1),'--','Color',red); xticks(a,x); xticklabels(a,n.Outage);
xtickangle(a,40); xlim(a,[.5 numel(x)+.5]);
ylim(a,[min([n.MinV_pu;q.MinV_pu;.93])-.015 1.04]);
legend(a,[h1 h2],{'Shift only','Shift + Q'},'Location','north','Orientation','horizontal','Box','off');
style(a,'Lowest bus voltage by outage  /  plant online','Voltage (pu)');
a=nexttile(L); hold(a,'on'); H=o.shunt;
h1=plot(a,H.ShuntRating_MVAr,H.Bus5_outage_pu,'o-','LineWidth',2.2,'Color',teal,'MarkerFaceColor',teal);
h2=plot(a,H.ShuntRating_MVAr,H.MaxV_light_pu,'s-','LineWidth',2.2,'Color',blue,'MarkerFaceColor',blue);
yline(a,c.voltageBand(1),'--','Color',red); yline(a,c.voltageBand(2),'--','Color',red);
legend(a,[h1 h2],{'Bus 5, line 4-5 out','Grid max, light load'},'Location','north','Box','off','Orientation','horizontal');
ylim(a,[min(H.Bus5_outage_pu)-.01 max([H.MaxV_light_pu;1.05])+.035]);
xlabel(a,'Shunt rating at 1 pu (MVAr)');
style(a,'Local compensation at bus 5','Voltage (pu)');
exportgraphics(f,fullfile(folder,'network.png'),'Resolution',145);
if showPlots, set(f,'Name','PV and BESS | Grid response','Visible','on'); end
clear clean
end

function f=canvas(w,h)
f=figure('Visible','off','Color','w','Position',[20 20 w h],'Units','pixels');
end

function dailyStyle(a,label,unit)
xlim(a,[0 24]); xticks(a,0:3:24);
style(a,label,unit);
end

function style(a,label,unit)
a.Box='off'; a.YGrid='on'; a.XGrid='on'; a.GridAlpha=.12;
a.FontName='Arial'; a.FontSize=10.5; a.TickDir='out'; a.TickLength=[.004 .004];
a.XColor=[.25 .32 .39]; a.YColor=a.XColor;
ylabel(a,unit);
title(a,label,'FontSize',12.5,'FontWeight','bold','Color',[.09 .19 .32]);
end
