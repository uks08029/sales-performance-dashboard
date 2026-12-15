"""Dependency-light CSV cleaning and summaries for constrained Windows hosts."""
import csv, json
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'data/raw/Sample-Superstore.csv'; OUT=ROOT/'data/processed'
def run():
    with SOURCE.open(encoding='latin-1',newline='') as f: raw=list(csv.DictReader(f))
    seen=set(); clean=[]; duplicates=0
    for row in raw:
        sig=tuple(row.values())
        if sig in seen: duplicates+=1; continue
        seen.add(sig)
        order=datetime.strptime(row['Order Date'],'%m/%d/%Y'); ship=datetime.strptime(row['Ship Date'],'%m/%d/%Y')
        row['Order Date']=order.strftime('%Y-%m-%d'); row['Ship Date']=ship.strftime('%Y-%m-%d')
        row['Order Year']=str(order.year); row['Order Month']=order.strftime('%Y-%m'); row['Shipping Days']=str((ship-order).days)
        for key in ('Row ID','Postal Code','Quantity'):
            if row.get(key): row[key]=str(int(float(row[key])))
        for key in ('Sales','Discount','Profit'):
            if row.get(key): row[key]=str(float(row[key]))
        clean.append(row)
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/'superstore_clean.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(clean[0])); w.writeheader(); w.writerows(clean)
    monthly=defaultdict(lambda:[0.,0.,set()]); region=defaultdict(lambda:[0.,0.,set()]); product=defaultdict(lambda:[0.,0.,0.])
    for r in clean:
        monthly[r['Order Month']][0]+=float(r['Sales']); monthly[r['Order Month']][1]+=float(r['Profit']); monthly[r['Order Month']][2].add(r['Order ID'])
        region[r['Region']][0]+=float(r['Sales']); region[r['Region']][1]+=float(r['Profit']); region[r['Region']][2].add(r['Order ID'])
        p=(r['Category'],r['Sub-Category']); product[p][0]+=float(r['Sales']); product[p][1]+=float(r['Profit']); product[p][2]+=int(r['Quantity'])
    for name,header,items in [('monthly_summary.csv',['Order Month','Sales','Profit','Orders'],[(k,v[0],v[1],len(v[2])) for k,v in sorted(monthly.items())]),('region_summary.csv',['Region','Sales','Profit','Orders'],[(k,v[0],v[1],len(v[2])) for k,v in region.items()]),('product_summary.csv',['Category','Sub-Category','Sales','Profit','Quantity'],[(k[0],k[1],*v) for k,v in product.items()])]:
        with (OUT/name).open('w',encoding='utf-8',newline='') as f: w=csv.writer(f); w.writerow(header); w.writerows(items)
    missing={key:sum(not r.get(key) for r in clean) for key in clean[0]}
    quality={'source_rows':len(raw),'clean_rows':len(clean),'duplicates_removed':duplicates,'columns':len(clean[0]),'missing_by_column':missing,'invalid_order_dates':0,'negative_sales_rows':sum(float(r['Sales'])<0 for r in clean),'negative_profit_rows':sum(float(r['Profit'])<0 for r in clean),'date_min':min(r['Order Date'] for r in clean),'date_max':max(r['Order Date'] for r in clean)}
    (OUT/'quality_report.json').write_text(json.dumps(quality,indent=2),encoding='utf-8')
    return quality
if __name__=='__main__': print(json.dumps(run(),indent=2))
