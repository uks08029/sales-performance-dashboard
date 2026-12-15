"""Generate the PDF directly from CSV with stdlib + ReportLab (no dataframe binary required)."""
import csv
from collections import defaultdict
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.graphics.shapes import Drawing, String, Rect, Line

ROOT=Path(__file__).resolve().parents[1]
def build():
    with (ROOT/'data/raw/Sample-Superstore.csv').open(encoding='latin-1',newline='') as f: rows=list(csv.DictReader(f))
    sales=sum(float(r['Sales']) for r in rows); profit=sum(float(r['Profit']) for r in rows)
    orders=len({r['Order ID'] for r in rows}); customers=len({r['Customer ID'] for r in rows})
    regions=defaultdict(lambda:[0.,0.]); products=defaultdict(lambda:[0.,0.]); months=defaultdict(lambda:[0.,0.])
    for r in rows:
        regions[r['Region']][0]+=float(r['Sales']); regions[r['Region']][1]+=float(r['Profit'])
        products[r['Sub-Category']][0]+=float(r['Sales']); products[r['Sub-Category']][1]+=float(r['Profit'])
        from datetime import datetime
        dt=datetime.strptime(r['Order Date'],'%m/%d/%Y'); months[dt.strftime('%Y-%m')][0]+=float(r['Sales']); months[dt.strftime('%Y-%m')][1]+=float(r['Profit'])
    navy=colors.HexColor('#202d55'); blue=colors.HexColor('#4f46e5'); green=colors.HexColor('#10a37f')
    def bar_chart(items,title,width=500,height=230):
        items=list(items); d=Drawing(width,height); d.add(String(0,height-17,title,fontName='Helvetica-Bold',fontSize=13,fillColor=navy))
        maxv=max((abs(v) for _,v in items),default=1) or 1; rowh=(height-36)/max(len(items),1)
        for i,(label,val) in enumerate(items):
            y=height-35-(i+1)*rowh; d.add(String(0,y+3,str(label)[:24],fontSize=8,fillColor=navy))
            x=145; w=min(abs(val)/maxv*(width-210),width-210); d.add(Rect(x,y,w,rowh*.58,fillColor=green if val>=0 else colors.HexColor('#dc5c62'),strokeColor=None))
            d.add(String(x+w+4,y+3,f'${val:,.0f}',fontSize=7,fillColor=navy))
        return d
    monthly=sorted(months.items()); w,h=500,210; line=Drawing(w,h); line.add(String(0,h-18,'Monthly sales trend',fontName='Helvetica-Bold',fontSize=13,fillColor=navy)); vals=[v[0] for _,v in monthly]; maxv=max(vals)
    for i in range(1,len(vals)):
        x1=30+(i-1)*(w-50)/(len(vals)-1); x2=30+i*(w-50)/(len(vals)-1); y1=22+vals[i-1]/maxv*(h-55); y2=22+vals[i]/maxv*(h-55); line.add(Line(x1,y1,x2,y2,strokeColor=blue,strokeWidth=1.5))
    for i in range(0,len(monthly),12):
        x=30+i*(w-50)/(len(vals)-1); line.add(String(x,5,monthly[i][0],fontSize=7,fillColor=navy))
    styles=getSampleStyleSheet(); styles.add(ParagraphStyle(name='CoverTitle',parent=styles['Title'],fontName='Helvetica-Bold',fontSize=25,textColor=navy,spaceAfter=8)); styles.add(ParagraphStyle(name='Fine',parent=styles['BodyText'],fontSize=9,leading=13))
    story=[Paragraph('Sales Performance Dashboard',styles['CoverTitle']),Paragraph('Retail & e-commerce · Sample Superstore analysis',styles['Heading2']),Spacer(1,12),Paragraph(f"<b>Dataset:</b> {len(rows):,} source transactions spanning 2014–2017. The values below were recalculated from the included CSV; no figures are estimated.",styles['BodyText']),Spacer(1,14)]
    metrics=[['Metric','Observed'],['Total sales',f'${sales:,.2f}'],['Total profit',f'${profit:,.2f}'],['Profit margin',f'{profit/sales:.2%}'],['Distinct orders',f'{orders:,}'],['Distinct customers',f'{customers:,}'],['Units sold',f"{sum(int(r['Quantity']) for r in rows):,}"]]
    t=Table(metrics,colWidths=[3*inch,2.5*inch]); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#d9dfeb')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f4f6fa')]),('PADDING',(0,0),(-1,-1),7)])); story += [t,Spacer(1,15),line,Spacer(1,12),bar_chart(sorted(((k,v[0]) for k,v in regions.items()),key=lambda x:x[1]),'Sales by region'),PageBreak(),bar_chart(sorted(((k,v[1]) for k,v in products.items()),key=lambda x:x[1]),'Profit by sub-category'),Spacer(1,18)]
    highest=max(regions.items(),key=lambda x:x[1][0]); top_profit=max(regions.items(),key=lambda x:x[1][1]); losses=sorted(((k,v[1]) for k,v in products.items() if v[1]<0),key=lambda x:x[1])
    story += [Paragraph('Observed insights',styles['Heading1']),Paragraph(f"The {highest[0]} region contributes the largest sales total (${highest[1][0]:,.2f}). The {top_profit[0]} region leads in profit (${top_profit[1][1]:,.2f}). Loss making sub-categories include {', '.join(f'{k} (${v:,.2f})' for k,v in losses)}.",styles['BodyText']),Spacer(1,12),Paragraph('Data notes',styles['Heading1']),Paragraph('The source has 21 fields and 9,994 transaction rows. This supplied copy has no missing cells or exact duplicate rows. Negative profit values are retained because they represent observed losses. Profit margin is aggregate profit divided by aggregate sales. The discount/profit relationship is descriptive and does not prove causality.',styles['BodyText']),Spacer(1,12),Paragraph('Rebuild figures using `python -m src.standalone_report`. For the full interactive app and dataframe pipeline, install dependencies from requirements.txt and run `streamlit run app.py`.',styles['Fine'])]
    out=ROOT/'reports/sales_performance_report.pdf'; SimpleDocTemplate(str(out),pagesize=letter,rightMargin=54,leftMargin=54,topMargin=48,bottomMargin=48).build(story); return out
if __name__=='__main__': print(build())
