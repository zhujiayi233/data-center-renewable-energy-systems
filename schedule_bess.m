function s = schedule_bess(c,d,mode)
% SCHEDULE_BESS  DC stored energy, AC charge/discharge at bus 12.
% raw: unrestricted PV; capped: spill; shift: store spill, discharge at night.
% Positive b = discharge. No grid charging. SOC at end of day equals initial.
assert(0<c.etaIn && c.etaIn<=1 && 0<c.etaOut && c.etaOut<=1);
assert(c.soc0>=c.socMin && c.soc0<=c.socMax && c.socMin>=0 && c.socMax<=1);
assert(c.limitMW>=0 && c.bessMW>=0 && c.bessMWh>0 && c.pcsMVA>=c.bessMW);
assert(ismember(string(mode),["raw","capped","shift"]));
n=length(d.hour); dt=d.dt;
e0=c.bessMWh*c.soc0; emax=c.bessMWh*c.socMax;
E=e0*ones(n+1,1); b=zeros(n,1); spill=b;
limit=c.limitMW;
if string(mode)=="raw", limit=inf; end
window = d.hour>=c.evening(1) & d.hour<c.evening(2);
assert(any(window) && all(d.pv(d.hour>=c.evening(1))<1e-8), ...
    'This simple policy assumes discharge after sunset.');
% If the evening window is short, charge only what can be released by its end.
% After sunset, the export cap and the PCS limit both constrain discharge.
emax=min(emax,e0+nnz(window)*dt*min(limit,c.bessMW)/c.etaOut);
for k=1:n
    excess=max(0,d.pv(k)-limit);
    if string(mode)=="shift"
        if window(k)
            % Spread remaining available energy uniformly over remaining time.
            target=max(0,E(k)-e0)*c.etaOut/(nnz(window(k:end))*dt);
            b(k)=min([target,c.bessMW,max(0,limit-d.pv(k))]);
        else
            b(k)=-min([excess,c.bessMW,max(0,(emax-E(k))/(dt*c.etaIn))]);
        end
    end
    spill(k)=max(0,excess+min(0,b(k)));
    E(k+1)=E(k)+dt*(max(0,-b(k))*c.etaIn-max(0,b(k))/c.etaOut);
end
s.p = d.pv-spill+b; s.b=b; s.spill=spill; s.E=E; s.soc=100*E/c.bessMWh;
s.charged=sum(max(-b,0))*dt; s.discharged=sum(max(b,0))*dt;
s.loss=s.charged*(1-c.etaIn)+s.discharged*(1/c.etaOut-1);
s.curtail=sum(spill)*dt; s.net=sum(s.p)*dt;
s.evening=sum(s.p(window))*dt;
s.energyError=sum(d.pv)*dt-s.curtail-s.net-s.loss-(E(end)-E(1));
assert(max(abs(b))<=c.bessMW+1e-8 && max(s.p)<=limit+1e-8 && min(s.p)>=-1e-8);
assert(min(E)>=c.socMin*c.bessMWh-1e-7 && max(E)<=emax+1e-7);
assert(abs(s.energyError)<1e-7 && abs(E(end)-e0)<1e-7, ...
    'Energy imbalance or insufficient evening window for cyclic operation.');
end
