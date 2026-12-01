from common import *
from pyspark.sql import functions as F
s=spark_session('03_aggregate'); metrics=[]
try:
    d=s.read.parquet(str(DATA/'clean'/'events')); d.createOrReplaceTempView('events'); n=d.count()
    for p in sorted((CODE/'sql').glob('*.sql')):
        start=time.perf_counter(); q=s.sql(p.read_text(encoding='utf-8')); q.write.mode('overwrite').parquet(str(DATA/'processed'/p.stem)); result=s.read.parquet(str(DATA/'processed'/p.stem))
        if 'events' in result.columns: assert result.agg(F.coalesce(F.sum('events'),F.lit(0))).first()[0]==n,p.name
        if p.stem=='kpi_session': assert result.where('purchase_sessions > cart_sessions OR cart_sessions > view_sessions OR view_sessions > sessions').count()==0
        out_csv('03_aggregate',p.stem+'.csv',rows(result.orderBy(*result.columns[:2]))); metrics.append(dict(table=p.stem,rows=result.count(),seconds=round(time.perf_counter()-start,3)))
    out_csv('03_aggregate','jobs.csv',metrics)
finally: s.stop()
