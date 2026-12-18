function r=regulated_flow(c,g,loadFactor,pPlant,pBattery,support)
% REGULATED_FLOW  Static remote regulation at bus 11 using bus 12 PCS VAr.
% Enforce converter circle and +/- qMax. No control-loop dynamics.
r=ac_flow(c,g,loadFactor,pPlant,0);
if ~support || ~g.connected, return; end
assert(abs(pBattery)<=c.bessMW+1e-7);
qLim=min(c.qMax,sqrt(max(0,c.pcsMVA^2-pBattery^2)));
v0=r.vm(11); dv=c.targetV-v0;
if abs(dv)<=c.qTolerance || qLim==0, return; end
q1=sign(dv)*qLim;
trial=ac_flow(c,g,loadFactor,pPlant,q1);
if abs(trial.vm(11)-c.targetV)<abs(dv), r=trial; end
if (trial.vm(11)-c.targetV)*dv<=0, return; end
% Bracketed interpolation. Keep whichever feasible set point is closest.
a=0; b=q1; va=v0; vb=trial.vm(11);
for j=1:16
    q=a+(b-a)*(c.targetV-va)/(vb-va);
    t=ac_flow(c,g,loadFactor,pPlant,q);
    v=t.vm(11);
    if abs(v-c.targetV)<abs(r.vm(11)-c.targetV), r=t; end
    if abs(v-c.targetV)<c.qTolerance, break; end
    if (v-c.targetV)*dv>0, b=q; vb=v; else, a=q; va=v; end
end
end
