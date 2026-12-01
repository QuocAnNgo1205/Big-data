from common import *
import sys, statistics
from pyspark.sql import functions as F
n,reps=map(int,sys.argv[1:]); s=spark_session('E4_cpu_'+str(n),n); timings=[]
try:
    s.conf.set('spark.sql.shuffle.partitions','16'); s.conf.set('spark.sql.adaptive.enabled','true')
    for i in range(reps+1):
        start=time.perf_counter(); d=s.read.parquet(str(DATA/'benchmark'/'flat')); q=d.groupBy('event_date','event_type').agg(F.count('*').alias('events'),F.sum(F.when(F.col('event_type')=='purchase',F.col('price')).otherwise(0)).alias('purchase_value')); sig=sorted(tuple(str(v) for v in r) for r in q.collect()); t=time.perf_counter()-start
        if i: timings.append(t)
    print(json.dumps(dict(experiment='E4',config=str(n),median_seconds=round(statistics.median(timings),5),runs_seconds=json.dumps(timings),disk_bytes='',output_groups=len(sig),input_events=sum(int(r[2]) for r in sig),signature=sig)))
finally: s.stop()
