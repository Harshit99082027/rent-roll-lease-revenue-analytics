"""Rent-roll and lease revenue analytics. Simulated rent roll (seeded) - see README."""
import json, os
import numpy as np, pandas as pd
rng=np.random.default_rng(7); os.makedirs("outputs",exist_ok=True)
cities=["Gurugram","Bengaluru","Mumbai","Hyderabad","Pune","Chennai"]
sectors=["Technology","BFSI","Retail","Logistics","Healthcare","Professional services"]
rows=[]
for i in range(180):
    area=int(rng.integers(1200,65000)); rent=float(rng.uniform(48,165))
    market=rent*float(rng.uniform(0.88,1.22)); esc=float(rng.choice([0,0.03,0.045,0.05,0.06],p=[.08,.22,.35,.25,.10]))
    start=pd.Timestamp("2021-01-01")+pd.Timedelta(days=int(rng.integers(0,1500)))
    term=int(rng.choice([36,60,60,84,108])); expiry=start+pd.DateOffset(months=term)
    rows.append(dict(lease_id=f"L{i+1:03d}",tenant=f"Tenant {i+1:03d}",city=cities[i%6],
        sector=sectors[int(rng.integers(0,6))],area_sqft=area,rent_psf=round(rent,2),
        market_rent_psf=round(market,2),annual_escalation=esc,lease_start=start.date(),
        lease_expiry=expiry.date(),monthly_rent_cr=round(area*rent/1e7,4),
        arrears_days=int(rng.choice([0,0,0,15,30,45,75,110],p=[.55,.1,.05,.1,.08,.05,.04,.03]))))
df=pd.DataFrame(rows); df["lease_expiry"]=pd.to_datetime(df.lease_expiry)
asof=pd.Timestamp("2026-01-01"); active=df[df.lease_expiry>=asof].copy()
active["months_to_expiry"]=(active.lease_expiry-asof).dt.days/30.44
active["annual_rent_cr"]=active.monthly_rent_cr*12
active["mark_to_market_pct"]=(active.market_rent_psf-active.rent_psf)/active.rent_psf*100
active.to_csv("outputs/rent_roll_active.csv",index=False)
walt=float(np.average(active.months_to_expiry,weights=active.annual_rent_cr)/12)
total=float(active.annual_rent_cr.sum())
exp12=active[active.months_to_expiry<=12]; exp24=active[active.months_to_expiry<=24]
top10=float(active.nlargest(10,"annual_rent_cr").annual_rent_cr.sum()/total*100)
by_sector=active.groupby("sector").annual_rent_cr.sum().sort_values(ascending=False)
by_city=active.groupby("city").agg(annual_rent_cr=("annual_rent_cr","sum"),leases=("lease_id","count"),
    avg_rent_psf=("rent_psf","mean"),walt_years=("months_to_expiry",lambda s: np.average(s,weights=active.loc[s.index,"annual_rent_cr"])/12)).reset_index()
by_city.to_csv("outputs/city_summary.csv",index=False)
expiry=active.assign(expiry_year=active.lease_expiry.dt.year).groupby("expiry_year").agg(
    leases=("lease_id","count"),annual_rent_cr=("annual_rent_cr","sum")).reset_index()
expiry["pct_of_rent"]=expiry.annual_rent_cr/total*100
expiry.to_csv("outputs/expiry_profile.csv",index=False)
below=active[active.mark_to_market_pct>5]
arrears=active[active.arrears_days>30]
summary=dict(leases_total=len(df),leases_active=len(active),annualised_rent_cr=round(total,2),
 walt_years=round(walt,2),expiring_12m_leases=len(exp12),expiring_12m_rent_pct=round(float(exp12.annual_rent_cr.sum()/total*100),2),
 expiring_24m_rent_pct=round(float(exp24.annual_rent_cr.sum()/total*100),2),
 top10_tenant_concentration_pct=round(top10,2),largest_sector=by_sector.index[0],
 largest_sector_pct=round(float(by_sector.iloc[0]/total*100),2),
 below_market_leases=len(below),below_market_uplift_cr=round(float((below.annual_rent_cr*below.mark_to_market_pct/100).sum()),2),
 arrears_over_30d_leases=len(arrears),arrears_rent_at_risk_cr=round(float(arrears.annual_rent_cr.sum()),2))
json.dump(summary,open("outputs/summary.json","w"),indent=2); print(json.dumps(summary,indent=2))
