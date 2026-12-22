# Rent-Roll and Lease Revenue Analytics

Lease-level analytics on a rent roll: weighted average lease term (WALT), expiry concentration, tenant and sector concentration, mark-to-market upside, and arrears risk. Built for portfolio, lease and transaction financial records that need to stay accurate and auditable.

## Data
**Simulated data, clearly labelled.** No client or company data is used. `analysis.py` generates a seeded simulated rent roll (seed 7): 180 leases across six Indian cities and six tenant sectors, of which 164 are active at 1 Jan 2026. Rents, market rents, escalations and arrears are simulated assumptions.

## Method
- Annualised rent per lease = area x rent per sq ft x 12; portfolio totals are rent-weighted, not lease-count weighted.
- WALT is rent-weighted months to expiry; expiry profile buckets annualised rent by expiry year.
- Mark-to-market compares contract rent with simulated market rent; leases more than 5% below market are flagged for renewal or re-letting upside.
- Arrears over 30 days are treated as revenue at risk and sized in rupees, not just counted.

## Findings (simulated rent roll)
- Annualised rent **Rs 760.14 crore** across 164 active leases; **WALT 3.41 years**.
- **13.29%** of annualised rent expires within 12 months (22 leases) and **27.18%** within 24 months, so renewal work is the near-term revenue risk.
- Top 10 tenants are only **14.08%** of rent; largest sector, Professional services, is **19.36%**. Concentration risk is low, expiry timing is the bigger exposure.
- 78 leases sit more than 5% below market rent, worth **Rs 52.42 crore** of annual mark-to-market uplift if re-let at market.
- 18 leases are over 30 days in arrears, putting **Rs 81.56 crore** of annualised rent at risk.

## Outputs
- `outputs/rent_roll_active.csv` - active leases with months to expiry and mark-to-market.
- `outputs/expiry_profile.csv` - leases and rent by expiry year.
- `outputs/city_summary.csv` - rent, average rent per sq ft and WALT by city.
- `outputs/summary.json` - headline metrics above.

## How to run
```bash
pip install -r requirements.txt
python analysis.py
```

## Limitations
Simulated market rents and arrears; no break options, rent-free periods, deposits, CAM recoveries or tenant credit ratings; mark-to-market assumes re-letting at market with no downtime or incentives. Real use needs the live rent roll and lease abstracts.
