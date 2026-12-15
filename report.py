from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
import matplotlib.pyplot as plt
from src.pipeline import load_and_clean, quality_report

ROOT=Path(__file__).resolve().parents[1]
def build_report():
    df=load_and_clean(); figdir=ROOT/'reports/figures'; figdir.mkdir(parents=True,exist_ok=True)
    monthly=df.groupby(df['Order Date'].dt.to_period('M').astype(str)).agg(Sales=('Sales','sum'),Profit=('Profit','sum'))
    region=df.groupby('Region').agg(Sales=('Sales','sum'),Profit=('Profit','sum')).sort_values('Sales')
    product=df.groupby('Sub-Category').agg(Sales=('Sales','sum'),Profit=('Profit','sum')).sort_values('Profit')
    plt.figure(figsize=(9,4)); plt.plot(monthly.index,monthly.Sales,color='#4f46e5',lw=2); plt.xticks(range(0,len(monthly),6),monthly.index[::6],rotation=35); plt.title('Monthly sales'); plt.ylabel('Sales ($)'); plt.tight_layout(); plt.savefig(figdir/'monthly_sales.png',dpi=160); plt.close()
    plt.figure(figsize=(8,4)); plt.barh(region.index,region.Sales,color='#4f46e5'); plt.title('Sales by region'); plt.xlabel('Sales ($)'); plt.tight_layout(); plt.savefig(figdir/'regional_sales.png',dpi=160); plt.close()
    plt.figure(figsize=(8,5)); plt.barh(product.index,product.Profit,color=['#d95f59' if x<0 else '#10a37f' for x in product.Profit]); plt.axvline(0,color='#344054',lw=.7); plt.title('Profit by sub-category'); plt.xlabel('Profit ($)'); plt.tight_layout(); plt.savefig(figdir/'subcategory_profit.png',dpi=160); plt.close()
    sales=df.Sales.sum(); profit=df.Profit.sum(); orders=df['Order ID'].nunique(); q=quality_report(clean=df)
    out=ROOT/'reports/sales_performance_report.pdf'; doc=SimpleDocTemplate(str(out),pagesize=letter,rightMargin=48,leftMargin=48,topMargin=48,bottomMargin=48)
    styles=getSampleStyleSheet(); styles.add(ParagraphStyle(name='Brand',parent=styles['Title'],textColor=colors.HexColor('#202d55'),fontSize=25,spaceAfter=8)); styles.add(ParagraphStyle(name='Small',parent=styles['BodyText'],fontSize=9,leading=13))
    story=[Paragraph('Sales Performance Dashboard',styles['Brand']),Paragraph('Retail & e-commerce · Superstore transaction analysis',styles['Heading2']),Spacer(1,12),Paragraph(f"<b>Dataset scope.</b> {len(df):,} cleaned transaction rows from {q['date_min']} to {q['date_max']}. Input rows: {q['source_rows']:,}; exact duplicates removed: {q['duplicates_removed']:,}. Figures below are computed directly from the supplied CSV.",styles['BodyText']),Spacer(1,14)]
    rows=[["Measure","Observed value"],["Sales",f"${sales:,.2f}"],["Profit",f"${profit:,.2f}"],["Profit margin",f"{profit/sales:.2%}"],["Distinct orders",f"{orders:,}"],["Units",f"{df.Quantity.sum():,.0f}"],["Customers",f"{df['Customer ID'].nunique():,}"]]
    t=Table(rows,colWidths=[3.2*inch,2.5*inch]); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#202d55')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#d9dfeb')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f4f6fa')]),('PADDING',(0,0),(-1,-1),7)])); story += [t,Spacer(1,15)]
    story += [Paragraph('Sales and seasonality',styles['Heading1']),Image(str(figdir/'monthly_sales.png'),width=7.1*inch,height=3.15*inch),Paragraph('Monthly revenue varies throughout the year. Use the interactive dashboard year and region filters to inspect subsets; this report aggregates the full dataset.',styles['Small']),Spacer(1,12),Paragraph('Regional performance',styles['Heading1']),Image(str(figdir/'regional_sales.png'),width=6.8*inch,height=3.4*inch),PageBreak(),Paragraph('Product profitability',styles['Heading1']),Image(str(figdir/'subcategory_profit.png'),width=7*inch,height=4.3*inch)]
    low=product.head(5); high=product.tail(5).iloc[::-1]
    story += [Paragraph('Observed patterns',styles['Heading1']),Paragraph(f"The highest revenue region is <b>{region.Sales.idxmax()}</b> (${region.Sales.max():,.2f}). The strongest profit region is <b>{region.Profit.idxmax()}</b> (${region.Profit.max():,.2f}). Sub-categories with the five lowest profit totals: {', '.join(f'{n} (${v:,.2f})' for n,v in low.Profit.items())}. Highest profit sub-categories: {', '.join(f'{n} (${v:,.2f})' for n,v in high.Profit.items())}.",styles['BodyText']),Spacer(1,10),Paragraph('Data quality and caveats',styles['Heading1']),Paragraph(f"Missing values are preserved rather than imputed. Postal Code has {q['missing_by_column'].get('Postal Code',0):,} missing entries. {q['negative_profit_rows']:,} rows have negative profit. Discount comparisons are descriptive; they do not establish causal effects. Profit margin is aggregate profit divided by aggregate sales.",styles['BodyText']),Spacer(1,12),Paragraph('Method: exact duplicate rows removed; dates parsed; numeric fields converted; sales/profit retained as supplied. Source: public Sample Superstore CSV included in this project. For reproducibility, run python -m src.pipeline and python -m src.report.',styles['Small'])]
    doc.build(story); return out
if __name__=='__main__': print(build_report())
