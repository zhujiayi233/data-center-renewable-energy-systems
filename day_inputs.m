function d = day_inputs(c,weather)
% DAY_INPUTS  Five-minute interval averages approximated by midpoint samples.
% Synthetic AC curves. There is no site irradiance or temperature measurement.
dt = c.dtMin/60;
assert(mod(1440,c.dtMin)==0 && c.dtMin>0);
d.hour=(0:dt:24-dt/2)'; t=d.hour+dt/2;
sun = max(0,sin(pi*(t-6)/12));
clearSky = min(1,1.08*sun.^1.45);
switch string(weather)
    case "clear"
        cloud = ones(size(t));
    case "cloudy"
        cloud = 1 - 0.64*exp(-0.5*((t-11.2)/0.32).^2) ...
                  - 0.80*exp(-0.5*((t-13.45)/0.23).^2) ...
                  - 0.30*exp(-0.5*((t-15.1)/0.48).^2);
    otherwise
        error('Expected clear or cloudy.');
end
d.pv=c.pvMW*clearSky.*cloud;
d.loadFactor=interp1([0 4 8 12 15 18 20 24],[.89 .82 .94 1 1.04 1.02 1.08 .89],t,'pchip');
d.dt=dt;
end
