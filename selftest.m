function tests = selftest(c)
% SELFTEST  Cross-check Newton against an independent Gauss-Seidel iteration
% on the unmodified case9 bus set, then stress storage and topology handling.
g=build_grid(c,0,true); ref=ac_flow(c,g,1,0,0);
v=ones(9,1); S=-g.load/g.base; S(2:3)=[1.63;0.85];
for it=1:5000
    last=v;
    for i=2:9
        Iv=g.Y(i,:)*v;
        if i<=3, S(i)=complex(real(S(i)),imag(v(i)*conj(Iv))); end
        v(i)=v(i)+(conj(S(i)/v(i))-Iv)/g.Y(i,i);
        if i<=3, v(i)=v(i)/abs(v(i)); end
    end
    if max(abs(last-v))<1e-12, break; end
end
tests.case9_voltage_difference_pu=max(abs(ref.V-v));
tests.case9_loss_MW=ref.lossMW;
tests.case9_bus9_pu=ref.vm(9);
assert(tests.case9_voltage_difference_pu<1e-8 && abs(ref.lossMW-4.954702)<1e-5);
assert(abs(ref.vm(9)-0.957621)<1e-6);
t=study_config(); d=day_inputs(t,"clear");
s=schedule_bess(t,d,"shift");
assert(abs(s.discharged-s.charged*t.etaIn*t.etaOut)<1e-8);
d.pv(:)=0; z=schedule_bess(t,d,"shift");
assert(all(z.b==0) && all(z.E==z.E(1)));
d.pv(d.hour>=6 & d.hour<18)=100; t.limitMW=50;
full=schedule_bess(t,d,"shift");
assert(abs(max(full.soc)-90)<1e-8 && abs(full.discharged-153.6)<1e-7);
assert(full.curtail>0 && abs(full.soc(end)-10)<1e-7);
tests.full_cycle_AC_MWh=full.discharged;
t.evening=[18 19]; limited=schedule_bess(t,d,"shift");
assert(abs(limited.discharged-50)<1e-7 && abs(limited.soc(end)-10)<1e-7);
a=ac_flow(c,build_grid(c,11),1,70,0);
b=ac_flow(c,build_grid(c,12),1,70,0);
assert(max(abs(a.V-b.V))<1e-10 && isnan(a.pct(11)));
assert(~build_grid(c,10).connected && ~build_grid(c,13).connected);
t=study_config(); t.targetV=1.15;
a=regulated_flow(t,build_grid(t),1,50,-50,true);
assert(abs(hypot(a.plantQ,50)-55)<1e-7);
tests.status="PASS";
end
