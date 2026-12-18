function c = study_config()
% STUDY_CONFIG  Plant and study assumptions. All AC powers use MW / MVAr.
% 除 9 节点测试网外，下列参数均为教学假设，不代表特定厂站或并网规范。
c.pvMW = 100;                 % AC nameplate at the collector
c.bessMW = 50;  c.bessMWh = 200;
c.socMin = 0.10; c.socMax = 0.90; c.soc0 = 0.10;
c.etaIn = 0.96; c.etaOut = 0.96; % one-way, includes PCS
c.limitMW = 70;               % net positive MW at bus 12 BEFORE step-up losses
c.evening = [18 22];          % local hours, half open [18,22)
c.dtMin = 5;
c.pcsMVA = 55; c.qMax = 25;   % symmetric reactive limit, active power priority
c.targetV = 1.00;             % regulated bus 11, 132 kV
c.voltageBand = [0.95 1.05]; % illustrative screening thresholds only
c.genV = [1.03; 1.02; 1.02]; % scheduled voltage in the extended study
c.genXd = [0.20;0.22;0.25]; % hypothetical subtransient X on 100 MVA base
c.sourceXFactors = [0.75 1 1.25];
c.lineKm = 30; c.lineR = 0.075; c.lineX = 0.38; % ohm/km per circuit
c.lineB = 3.0e-6;             % shunt susceptance, S/km per phase
c.lineMVA = 80;               % per circuit
% [rating MVA, R pu, X pu] on each transformer's own base, nominal taps
c.gridTransformer = [180 0.004 0.12];  % 345 / 132 kV
c.plantTransformer = [125 0.005 0.11]; % 132 / 33 kV
c.loadSweep = (0.70:0.025:1.50)';
c.capSweep = (50:5:100)';
c.shuntSweep = (0:5:25)';      % sensitivity only: fixed shunt at grid bus 5, MVAr at 1 pu
c.pfTolerance = 1e-9; c.maxIter = 25;
c.qTolerance = 1e-5;
end
