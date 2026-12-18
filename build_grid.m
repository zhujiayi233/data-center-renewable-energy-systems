function g = build_grid(c, outage, reference)
% BUILD_GRID  Rebuild a positive-sequence pi network after one branch outage.
% Buses 1:9 use numeric data from MATPOWER 6.0 case9 (Chow, p.70).
% https://matpower.org/docs/ref/matpower6.0/case9.html
% Rows: from, to, R pu, X pu, total B pu, limit MVA. All pu on 100 MVA.
if nargin < 2, outage = 0; end
if nargin < 3, reference = false; end
g.base = 100;
e = [1 4 0     .0576 0    250
     4 5 .017  .092  .158 250
     5 6 .039  .170  .358 150
     3 6 0     .0586 0    300
     6 7 .0119 .1008 .209 150
     7 8 .0085 .072  .149 250
     8 2 0     .0625 0    250
     8 9 .032  .161  .306 250
     9 4 .010  .085  .176 250];
labels = ["G1-4";"4-5";"5-6";"G3-6";"6-7";"7-8";"8-G2";"8-9";"9-4"];
g.kV = 345*ones(9,1);
g.vg = [1;1;1];
if ~reference
    zbase = 132^2 / g.base;
    line = [10 11 c.lineKm*[c.lineR c.lineX]/zbase ...
        c.lineB*c.lineKm*zbase c.lineMVA];
    t1 = c.gridTransformer; t2 = c.plantTransformer;
    e = [e; 9 10 t1(2:3)*g.base/t1(1) 0 t1(1); line; line;
         11 12 t2(2:3)*g.base/t2(1) 0 t2(1)];
    labels = [labels; "T-grid"; "132-A"; "132-B"; "T-plant"];
    g.kV = [g.kV;132;132;33];
    g.vg = c.genV;
end
g.reference = reference;
g.load = zeros(length(g.kV),1);
g.load([5 7 9]) = [90+30i;100+35i;125+50i];
g.pmin = [10;10;10]; g.pmax = [250;300;270]; g.qmax = 300;
g.labels = labels; g.allEdges = e;
on = true(size(e,1),1);
if outage, on(outage)=false; end
% Keep the component serving all loads. A disconnected plant trips.
n = length(g.kV);
adj = graph(e(on,1),e(on,2),[],n);
zone = conncomp(adj);
keep = zone == zone(9);
assert(all(keep([5 7 9])), 'Unsupported load island.');
g.bus = find(keep(:)); g.ngrid = n;
g.gens = find(keep(1:3)); g.gens = g.gens(:);
g.connected = ~reference && keep(end);
g.active = find(on & keep(e(:,1))' & keep(e(:,2))');
a = e(g.active,:);
[~,f] = ismember(a(:,1),g.bus); [~,t] = ismember(a(:,2),g.bus);
m = length(f); nb = length(g.bus);
F = zeros(m,nb); T = F;
F(sub2ind([m nb],(1:m)',f))=1; T(sub2ind([m nb],(1:m)',t))=1;
ys = 1./complex(a(:,3),a(:,4)); yc = 1i*a(:,5)/2;
g.Yf = ys.*(F-T) + yc.*F;
g.Yt = ys.*(T-F) + yc.*T;
g.Y = F.'*g.Yf + T.'*g.Yt;
g.Yseries = (F-T).'*(ys.*(F-T));
g.f = f; g.t = t;
g.pq = find(g.bus>3); % generators first, first remaining generator is slack
end
