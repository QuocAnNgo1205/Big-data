from common import *
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
out=RESULTS/'05_make_figures'; out.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','figure.dpi':140,'axes.spines.top':False,'axes.spines.right':False})
def load(folder,name):
    p=RESULTS/folder/name
    return pd.read_csv(p) if p.exists() else None
def save(fig,name):
    fig.tight_layout(); fig.savefig(out/(name+'.png'),bbox_inches='tight'); plt.close(fig)
def bar(df,x,y,title,name):
    fig,ax=plt.subplots(figsize=(8,4)); ax.bar(df[x].astype(str),df[y]); ax.set_title(title); ax.tick_params(axis='x',rotation=20); ax.grid(axis='y',alpha=.2); save(fig,name)
a=load('01_ingest_to_lake','ingest.csv')
if a is not None: bar(a,'month','rows_in','Số sự kiện đầu vào theo tháng','01_volume')
a=load('02a_profile_raw','missing_by_month.csv')
if a is not None:
    cols=[c for c in a if c.startswith('missing_')]; p=a.set_index('month')[cols].div(a.set_index('month')['rows'],axis=0)*100; p.columns=[c.removeprefix('missing_') for c in p]; fig,ax=plt.subplots(figsize=(9,4.8)); p.T.plot.bar(ax=ax); ax.set_ylabel('%'); ax.set_title('Tỷ lệ thiếu dữ liệu trước chuẩn hóa'); save(fig,'02_missing')
a=load('02_clean','summary.csv')
if a is not None:
    fig,ax=plt.subplots(figsize=(8,4)); a.set_index('month')[['clean','rejected','duplicates']].plot.bar(stacked=True,ax=ax); ax.set_title('Đối soát số dòng theo tháng'); save(fig,'03_clean')
a=load('02_clean','policy_comparison.csv')
if a is not None:
    fig,ax=plt.subplots(figsize=(8,4)); a.pivot(index='month',columns='policy',values='purchase_value').plot.bar(ax=ax); ax.set_title('Độ nhạy giá trị mua theo chính sách'); save(fig,'04_policies')
a=load('03_aggregate','kpi_daily.csv')
if a is not None:
    a=a.sort_values('event_date'); fig,ax=plt.subplots(figsize=(9,4)); ax.plot(pd.to_datetime(a.event_date),a.events,label='Sự kiện'); ax.plot(pd.to_datetime(a.event_date),a.purchases,label='Lượt mua'); ax.legend(); ax.set_title('Hành vi theo ngày (UTC)'); fig.autofmt_xdate(); save(fig,'05_daily')
a=load('03_aggregate','kpi_hourly_dow.csv')
if a is not None and not a.empty:
    p=a.pivot(index='event_dow',columns='event_hour',values='events').reindex(index=range(1,8),columns=range(24)).fillna(0); fig,ax=plt.subplots(figsize=(9,4)); im=ax.imshow(p,aspect='auto'); ax.set_yticks(range(7),['CN','T2','T3','T4','T5','T6','T7']); ax.set_xticks(range(0,24,2)); ax.set_title('Mật độ sự kiện theo giờ và thứ (UTC)'); fig.colorbar(im,ax=ax); save(fig,'06_heatmap')
a=load('03_aggregate','kpi_event_month.csv')
if a is not None:
    fig,ax=plt.subplots(figsize=(8,4)); a.pivot(index='month',columns='event_type',values='events').fillna(0).plot.bar(ax=ax); ax.set_title('Cơ cấu hành vi theo tháng'); save(fig,'07_event_month')
a=load('03_aggregate','kpi_brand.csv')
if a is not None:
    p=a[a.brand!='(unknown)'].nlargest(10,'purchase_value').sort_values('purchase_value'); fig,ax=plt.subplots(figsize=(8,4)); ax.barh(p.brand,p.purchase_value); ax.set_title('10 thương hiệu theo giá trị sự kiện mua'); save(fig,'08_brand')
a=load('03_aggregate','kpi_session.csv')
if a is not None:
    fig,ax=plt.subplots(figsize=(8,4)); a.set_index('month')[['view_sessions','cart_sessions','purchase_sessions']].plot.bar(ax=ax); ax.set_title('Phễu phiên theo cùng sản phẩm (có thứ tự)'); save(fig,'09_funnel')
a=load('04_benchmark','benchmarks.csv')
if a is not None:
    for e in sorted(a.experiment.unique()): bar(a[a.experiment==e],'config','median_seconds',e+' — thời gian trung vị (giây)','10_'+e)
a=load('04b_pandas_memory','memory.csv')
if a is not None:
    p=a[a.status=='OK']; fig,ax=plt.subplots(figsize=(8,4));
    for engine,g in p.groupby('engine'): ax.plot(g.months,g.peak_gib,marker='o',label=engine)
    ax.set_xticks([1,2,3]); ax.set_ylabel('GiB'); ax.set_title('RSS đỉnh cây tiến trình'); ax.legend(); save(fig,'11_memory')
