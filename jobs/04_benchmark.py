from common import *
import argparse, statistics, sys
from pyspark.sql import functions as F
from pyspark.sql.types import StructType
ap=argparse.ArgumentParser(); ap.add_argument('--quick',action='store_true'); a=ap.parse_args()
reps=1 if a.quick else 3; records=[]; baseline=None

def query(d):
    return d.groupBy('event_date','event_type').agg(F.count('*').alias('events'),F.sum(F.when(F.col('event_type')=='purchase',F.col('price')).otherwise(0)).alias('purchase_value'))
def measure(s,label,config,read,expected=None,bytes_on_disk=None):
    times=[]; result=None
    for i in range(reps+1):
        start=time.perf_counter(); q=query(read()); result=sorted(tuple(str(v) for v in r) for r in q.collect()); elapsed=time.perf_counter()-start
        if i: times.append(elapsed)
    if expected is not None: assert result==expected,(label,config)
    rec=dict(experiment=label,config=config,median_seconds=round(statistics.median(times),5),runs_seconds=json.dumps(times),disk_bytes=bytes_on_disk if bytes_on_disk is not None else '',output_groups=len(result),input_events=sum(int(r[2]) for r in result))
    records.append(rec); out_csv('04_benchmark','benchmarks.csv',records); print(rec,flush=True)
    plan=RESULTS/'04_benchmark'/f'{label}_{config}'.replace('/','_'); plan.with_suffix('.txt').write_text(q._jdf.queryExecution().toString(),encoding='utf-8')
    return result
s=spark_session('04_benchmark',2)
base=DATA/'clean'/'events'; work=DATA/'benchmark'; flat=work/'flat'; csvp=work/'csv'
try:
    d=s.read.parquet(str(base)); schema=d.schema
    # Both formats contain the same full cleaned columns, unpartitioned; query projects only required columns.
    d.write.mode('overwrite').parquet(str(flat)); d.write.mode('overwrite').option('header',True).option('timestampFormat',"yyyy-MM-dd HH:mm:ss").csv(str(csvp))
    p=lambda:s.read.parquet(str(flat)); c=lambda:s.read.schema(schema).option('header',True).option('timestampFormat','yyyy-MM-dd HH:mm:ss').csv(str(csvp))
    baseline=measure(s,'E1','parquet',p,bytes_on_disk=path_size(flat)); measure(s,'E1','csv',c,baseline,path_size(csvp))
    read_month=lambda:s.read.parquet(str(base)).where('year=2019 AND month=11')
    b=measure(s,'E2','partitioned',read_month); measure(s,'E2','unpartitioned',lambda:p().where('year=2019 AND month=11'),b)
    # Record candidate files by layout, not physical bytes actually read.
    out_json('04_benchmark','partition_layout.json',{'partitioned_candidate_files':len(list((base/'year=2019'/'month=11').glob('*.parquet'))),'unpartitioned_candidate_files':len(list(flat.rglob('*.parquet'))),'partitioned_candidate_bytes':path_size(base/'year=2019'/'month=11'),'unpartitioned_candidate_bytes':path_size(flat)})
    for n in ([16,64] if a.quick else [2,8,16,64,200]):
        s.conf.set('spark.sql.adaptive.enabled','false'); s.conf.set('spark.sql.shuffle.partitions',str(n)); measure(s,'E3',str(n),p,baseline)
    s.conf.set('spark.sql.adaptive.enabled','true'); s.conf.set('spark.sql.shuffle.partitions','200'); measure(s,'E3','200_AQE',p,baseline)
    s.conf.set('spark.sql.shuffle.partitions','16')
    for n in [1,2,3]:
        measure(s,'E5',str(n)+'_months',lambda n=n:s.read.parquet(str(base)).where(F.col('month').between(10,9+n)),baseline if n==3 else None)
finally: s.stop()
# New process per CPU configuration: SparkContext master cannot reliably be changed in place.
import subprocess
for n in ([1,2] if a.quick else [1,2,4,8]):
    cmd=[sys.executable,str(CODE/'jobs'/'benchmark_cpu.py'),str(n),str(reps)]
    output=subprocess.check_output(cmd,text=True,encoding='utf-8',errors='replace')
    item=None
    for line in reversed(output.splitlines()):
        try:
            candidate=json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(candidate,dict) and candidate.get('experiment')=='E4' and 'signature' in candidate:
            item=candidate
            break
    if item is None:
        raise RuntimeError(f'No E4 JSON result in worker output for {n} cores:\n{output}')
    # JSON roundtrip turns tuples into lists.
    signature=item.pop('signature',None); assert signature==[list(r) for r in baseline]
    records.append(item); out_csv('04_benchmark','benchmarks.csv',records)
