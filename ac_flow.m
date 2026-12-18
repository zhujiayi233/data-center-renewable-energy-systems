function r = ac_flow(c,g,loadFactor,pPlant,qPlant)
% AC_FLOW  Polar Newton-Raphson. V at generators fixed; report limit breaches.
% Bus numbering in returned arrays is the original numbering, including outages.
assert(isfinite(loadFactor) && loadFactor>0 && isfinite(pPlant) && isfinite(qPlant));
if ~g.connected, pPlant=0; qPlant=0; end
ng = length(g.gens); nb = length(g.bus);
S = -g.load(g.bus)*loadFactor;
if g.connected, S(end) = S(end) + complex(pPlant,qPlant); end
if g.reference
    pg = [0;163;85];
else
    % Illustrative redispatch, proportional to nominal pre-study dispatch.
    % Slack covers residual losses. This is NOT an optimal or transient response.
    weight = [72.3;163;85]; weight = weight(g.gens);
    pg = -sum(real(S))*weight/sum(weight);
end
S(1:ng) = S(1:ng) + pg;
S = S/g.base;
pq = g.pq; free = 2:nb;
V = ones(nb,1); V(1:ng)=g.vg(g.gens);
ok = false;
for k=0:c.maxIter
    I = g.Y*V;
    dS = S - V.*conj(I);
    err = [real(dS(free));imag(dS(pq))];
    mismatch = norm(err,inf);
    if mismatch<c.pfTolerance, ok=true; break; end
    if k==c.maxIter || any(~isfinite(V)), break; end
    D = diag(V); E = diag(V./abs(V)); JI = diag(I);
    da = 1i*D*conj(JI - g.Y*D);
    dm = D*conj(g.Y*E) + conj(JI)*E;
    J = [real(da(free,free)) real(dm(free,pq))
         imag(da(pq,free))   imag(dm(pq,pq))];
    if rcond(J)<1e-13, break; end
    step = J\err;
    va=angle(V); vm=abs(V);
    va(free)=va(free)+step(1:nb-1);
    vm(pq)=vm(pq)+step(nb:end);
    if any(vm<=0), break; end
    V = vm.*exp(1i*va);
end
if ~ok
    error('ac_flow:NoSolution','No convergence at load %.3f, P %.3f, Q %.3f, mismatch %.2g', ...
        loadFactor,pPlant,qPlant,mismatch);
end
r.iter = k; r.residual=mismatch;
r.V = nan(g.ngrid,1); r.V(g.bus)=V;
r.vm = abs(r.V);
r.generation = zeros(3,1);
r.generation(g.gens)=g.base*V(1:ng).*conj(I(1:ng));
P = real(r.generation(g.gens));
r.genOK = all(P>=g.pmin(g.gens)-1e-6 & P<=g.pmax(g.gens)+1e-6) ...
    && all(abs(imag(r.generation))<=g.qmax+1e-6);
Sf = g.base*V(g.f).*conj(g.Yf*V); St = g.base*V(g.t).*conj(g.Yt*V);
m = numel(g.labels);
r.Sf = nan(m,1); r.St = nan(m,1);
r.Sf(g.active)=Sf; r.St(g.active)=St;
r.pct = 100*max(abs(r.Sf),abs(r.St))./g.allEdges(:,6);
[r.maxPct,id]=max(r.pct,[],'omitnan'); r.worst=g.labels(id);
r.vmin = min(abs(V)); r.vmax=max(abs(V));
r.voltOK = r.vmin>=c.voltageBand(1) && r.vmax<=c.voltageBand(2);
r.lossMW = sum(real(Sf+St));
r.balanceMW = sum(real(r.generation))+pPlant-real(sum(g.load))*loadFactor-r.lossMW;
r.plantMW = pPlant; r.plantQ = qPlant; r.poiMW = 0; r.poiQ = 0;
if g.connected
    % Branch 13 goes from bus 11 to 12. Positive sign denotes plant export.
    r.poiMW = -real(r.Sf(13)); r.poiQ = -imag(r.Sf(13));
end
end
