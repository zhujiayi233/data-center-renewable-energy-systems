"""Each command is per campus unless dispatch is a dictionary."""
both_off=['AB4','BB4']
specs=[
('01 Noon - PV and charge',dict(pv=900,pcs=-400,soc=40)),
('02 Full - curtail PV',dict(pv=500,pcs=0,soc=90)),
('03 Cloud over A',dict(pv={'A':150,'B':900},pcs={'A':120,'B':-400},soc=55)),
('04 Night - no storage',dict(pv=0,pcs=0,soc=90)),
('05 Peak - 270 MW each',dict(pv=0,pcs=270,soc=90)),
('06 Loss of A grid bank',dict(pv=0,pcs=0,outages=['AT1'])),
('07 Loss of A load bank',dict(pv=0,pcs=270,outages=['AL1a'])),
('08 Open West to A 400 kV',dict(pv=0,pcs=0,outages=['West-A'])),
('09 Loss of A gas unit 2',dict(pv=0,pcs={'A':520,'B':270},outages=['AGT2'],soc=75)),
('10 Peak - one BESS out each',dict(pv=0,pcs=270,outages=both_off,soc=90)),
('11 A island - B on grid',dict(pv=0,pcs={'A':510,'B':270},islands='A',outages=['AB4'],soc=21)),
('12 Both islands - bridge',dict(pv=0,pcs=510,islands='AB',outages=both_off,soc=21)),
('13 Both islands - diesel',dict(pv=0,pcs=0,islands='AB',diesel_mw=510,outages=both_off,soc=13)),
('14 Stress - two BESS out A',dict(pv=0,pcs={'A':400,'B':270},islands='A',outages=['AB3','AB4'],soc=30)),
('15 Noon - no PV cap',dict(pv=900,pcs=0,soc=90))]
