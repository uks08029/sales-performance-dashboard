from pathlib import Path
import csv, io, json
from collections import defaultdict
from datetime import datetime
import streamlit as st
import plotly.graph_objects as go

ROOT=Path(__file__).parent
st.set_page_config(page_title="Northstar | Sales Intelligence",page_icon="◈",layout="wide",initial_sidebar_state="expanded")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif} .block-container{padding-top:1.6rem;max-width:1500px}
.hero{padding:25px 29px;border-radius:18px;background:linear-gradient(115deg,#111a36,#263c70);color:white;margin-bottom:22px}
.hero h1{font-family:Manrope,sans-serif;font-size:30px;margin:0 0 5px}.hero p{color:#c7d2e8;margin:0}
div[data-testid="stMetric"]{background:#fff;padding:18px 19px;border:1px solid #e8ebf2;border-radius:15px;box-shadow:0 3px 12px #17203308}
div[data-testid="stMetricLabel"]{color:#67738b;font-weight:600} div[data-testid="stMetricValue"]{font-family:Manrope,sans-serif;color:#172033}
section[data-testid="stSidebar"]{background:#111a30} section[data-testid="stSidebar"] *{color:#eef2ff}
</style>""",unsafe_allow_html=True)

@st.cache_data
def load_rows():
    path=ROOT/'data/processed/superstore_clean.csv'
    if not path.exists(): path=ROOT/'data/raw/Sample-Superstore.csv'
    with path.open(encoding='utf-8' if path.parent.name=='processed' else 'latin-1',newline='') as f: rows=list(csv.DictReader(f))
    for r in rows:
        r['Sales']=float(r['Sales']); r['Profit']=float(r['Profit']); r['Quantity']=int(float(r['Quantity'])); r['Discount']=float(r['Discount'])
        date=r['Order Date']; r['_date']=datetime.strptime(date,'%Y-%m-%d' if '-' in date else '%m/%d/%Y'); r['_year']=str(r['_date'].year)
    return rows
rows=load_rows()
pages=["Executive Overview","Sales Analytics","Product Analytics","Regional Analytics","Profit Analytics","Data Quality"]
st.sidebar.markdown("## ◈ NORTHSTAR"); st.sidebar.caption("SALES INTELLIGENCE · US RETAIL")
page=st.sidebar.radio("WORKSPACE",pages,label_visibility='visible')
years=sorted({r['_year'] for r in rows}); regions=sorted({r['Region'] for r in rows}); cats=sorted({r['Category'] for r in rows})
st.sidebar.markdown('---'); st.sidebar.markdown('### Refine data')
sy=st.sidebar.multiselect('Order year',years,default=years); sr=st.sidebar.multiselect('Region',regions,default=regions); sc=st.sidebar.multiselect('Category',cats,default=cats)
d=[r for r in rows if r['_year'] in sy and r['Region'] in sr and r['Category'] in sc]
if not d: st.warning('No records match these filters.'); st.stop()
st.sidebar.caption(f"{len(d):,} transaction rows · {min(r['_date'] for r in d):%b %Y}–{max(r['_date'] for r in d):%b %Y}")
st.markdown(f'<div class="hero"><h1>{page}</h1><p>Performance intelligence · {min(r["_date"] for r in d):%b %Y} — {max(r["_date"] for r in d):%b %Y}</p></div>',unsafe_allow_html=True)
sales=sum(r['Sales'] for r in d); profit=sum(r['Profit'] for r in d); orders=len({r['Order ID'] for r in d}); margin=profit/sales if sales else 0
def kpis():
    cols=st.columns(4)
    for col,label,value in zip(cols,['Net sales','Profit','Orders','Profit margin'],[f'${sales:,.0f}',f'${profit:,.0f}',f'{orders:,}',f'{margin:.1%}']): col.metric(label,value)
def agg(key):
    out=defaultdict(lambda:[0.,0.,0.,set(),0.])
    for r in d:
        k=key(r); z=out[k]; z[0]+=r['Sales']; z[1]+=r['Profit']; z[2]+=r['Quantity']; z[3].add(r['Order ID']); z[4]+=r['Discount']
    return out
def plot(fig):
    fig.update_layout(template='plotly_white',paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',margin=dict(l=12,r=12,t=46,b=12),font=dict(family='DM Sans',color='#26334d'),legend_title_text='')
    st.plotly_chart(fig,use_container_width=True)
def grouped_bar(values,title,color='#4f46e5',horizontal=False):
    items=sorted(values.items(),key=lambda x:x[1])
    f=go.Figure(go.Bar(x=[v for k,v in items] if horizontal else [k for k,v in items],y=[k for k,v in items] if horizontal else [v for k,v in items],orientation='h' if horizontal else 'v',marker_color=color))
    f.update_layout(title=title); plot(f)
def monthly():
    a=agg(lambda r:r['_date'].strftime('%Y-%m')); keys=sorted(a); f=go.Figure()
    f.add_trace(go.Scatter(x=keys,y=[a[k][0] for k in keys],name='Sales',mode='lines',line=dict(color='#4f46e5',width=3)))
    f.add_trace(go.Scatter(x=keys,y=[a[k][1] for k in keys],name='Profit',mode='lines',line=dict(color='#10a37f',width=3)))
    f.update_layout(title='Monthly sales and profit trend',xaxis_title='Month'); plot(f)
def table(rows_in,headers):
    st.markdown('| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+'\n'.join('| '+' | '.join(str(v) for v in row)+' |' for row in rows_in))
def download():
    b=io.StringIO(); fields=[k for k in rows[0] if not k.startswith('_')]; w=csv.DictWriter(b,fieldnames=fields); w.writeheader(); w.writerows([{k:r[k] for k in fields} for r in d]); st.download_button('Download filtered CSV',b.getvalue().encode('utf-8'),'sales_filtered.csv','text/csv')
if page=='Executive Overview':
    kpis(); c=st.columns([1.55,1])
    with c[0]: monthly()
    with c[1]:
        a=agg(lambda r:r['Category']); f=go.Figure(go.Pie(labels=list(a),values=[a[k][0] for k in a],hole=.64,marker_colors=['#4f46e5','#10a37f','#f59e0b'])); f.update_layout(title='Sales mix by category'); plot(f)
    c=st.columns(2)
    with c[0]: grouped_bar({k:v[0] for k,v in agg(lambda r:r['Region']).items()},'Sales by region',horizontal=True)
    with c[1]: grouped_bar({k:v[1] for k,v in agg(lambda r:r['Sub-Category']).items()},'Profit by sub-category',horizontal=True)
elif page=='Sales Analytics':
    kpis(); monthly(); a=agg(lambda r:r['Segment']); grouped_bar({k:v[0] for k,v in a.items()},'Sales by customer segment')
    f=go.Figure(go.Histogram(x=[r['Sales'] for r in d],nbinsx=48,marker_color='#4f46e5')); f.update_layout(title='Transaction sales distribution'); plot(f)
elif page=='Product Analytics':
    kpis(); a=agg(lambda r:(r['Category'],r['Sub-Category'])); labels=[' / '.join(k) for k in a]
    f=go.Figure(go.Treemap(labels=labels,parents=[k[0] for k in a],ids=labels,values=[a[k][0] for k in a],marker=dict(colors=[a[k][1] for k in a],colorscale='RdYlGn',colorbar=dict(title='Profit')))); f.update_layout(title='Product portfolio · size = sales, color = profit'); plot(f)
    f=go.Figure(go.Scatter(x=[a[k][0] for k in a],y=[a[k][1] for k in a],mode='markers+text',text=[k[1] for k in a],textposition='top center',marker=dict(size=[max(8,a[k][2]**.5) for k in a],color=['#4f46e5' if k[0]=='Furniture' else '#10a37f' if k[0]=='Office Supplies' else '#f59e0b' for k in a]))); f.update_layout(title='Product group sales vs profit',xaxis_title='Sales',yaxis_title='Profit'); plot(f)
    table([(k[0],k[1],f'${v[0]:,.0f}',f'${v[1]:,.0f}',int(v[2])) for k,v in sorted(a.items(),key=lambda z:z[1][0],reverse=True)],['Category','Sub-category','Sales','Profit','Units'])
elif page=='Regional Analytics':
    kpis(); a=agg(lambda r:(r['Region'],r['State'])); labels=[f'{k[0]} · {k[1]}' for k in a]
    f=go.Figure(go.Treemap(labels=labels,parents=[k[0] for k in a],ids=labels,values=[a[k][0] for k in a],marker=dict(colors=[a[k][1] for k in a],colorscale='RdYlGn',colorbar=dict(title='Profit')))); f.update_layout(title='Regional footprint · size = sales, color = profit'); plot(f)
    f=go.Figure(go.Scatter(x=[v[0] for v in a.values()],y=[v[1] for v in a.values()],mode='markers',text=[k[1] for k in a],marker=dict(size=[max(8,v[3].__len__()**.5*2) for v in a.values()],color=['#4f46e5' if k[0]=='West' else '#10a37f' if k[0]=='East' else '#f59e0b' for k in a]))); f.update_layout(title='State performance',xaxis_title='Sales',yaxis_title='Profit'); plot(f)
    table([(k[0],k[1],f'${v[0]:,.0f}',f'${v[1]:,.0f}',len(v[3])) for k,v in sorted(a.items(),key=lambda z:z[1][0],reverse=True)[:20]],['Region','State','Sales','Profit','Orders'])
elif page=='Profit Analytics':
    kpis(); a=agg(lambda r:r['Sub-Category']); grouped_bar({k:v[1] for k,v in a.items()},'Profit contribution by sub-category',horizontal=True)
    f=go.Figure(go.Scatter(x=[v[4]/sum(1 for r in d if r['Sub-Category']==k) for k,v in a.items()],y=[v[1]/v[0] if v[0] else 0 for k,v in a.items()],mode='markers+text',text=list(a),textposition='top center',marker=dict(size=[max(10,v[0]**.32) for v in a.values()],color=[v[1] for v in a.values()],colorscale='RdYlGn',showscale=True))); f.update_layout(title='Average discount vs profit margin',xaxis_title='Average discount',yaxis_title='Profit margin'); plot(f)
    st.caption('Discount comparison is descriptive and does not establish causality.')
else:
    qpath=ROOT/'data/processed/quality_report.json'; q=json.loads(qpath.read_text(encoding='utf-8')) if qpath.exists() else {'source_rows':len(rows),'clean_rows':len(rows),'duplicates_removed':0,'missing_by_column':{}}
    st.subheader('Source validation'); cols=st.columns(3); cols[0].metric('Source rows',f"{q['source_rows']:,}"); cols[1].metric('Exact duplicates removed',str(q['duplicates_removed'])); cols[2].metric('Missing cells',str(sum(q['missing_by_column'].values())))
    table([(k,str(v)) for k,v in q['missing_by_column'].items()],['Column','Missing values'])
    losses=sum(r['Profit']<0 for r in d); st.metric('Loss making transaction rows',f'{losses:,}'); st.caption('Negative profit values are retained as observed business outcomes.')
st.markdown('---'); download()
