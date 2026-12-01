from common import *
from pyspark.sql import functions as F
s=spark_session('01_ingest_to_lake'); stats=[]
try:
    for m,abbr in MONTHS:
        p=DATA/'raw'/f'2019-{abbr}.csv'
        with p.open(encoding='utf-8-sig',newline='') as f:
            reader=csv.reader(f); assert next(reader)==COLS, f'Unexpected header: {p}'; n=sum(1 for r in reader if r and any(r))
        start=time.perf_counter(); df=csv_input(s,p).withColumn('source_file',F.lit(p.name)).withColumn('year',F.lit(2019)).withColumn('month',F.lit(m))
        target=DATA/'lake'/'year=2019'/f'month={m}'
        df.drop('year','month').write.mode('overwrite').parquet(str(target))
        actual=s.read.parquet(str(target)).count(); assert n==actual,(p.name,n,actual)
        stats.append(dict(month=m,rows_in=n,rows_out=actual,csv_bytes=p.stat().st_size,parquet_bytes=path_size(target),seconds=round(time.perf_counter()-start,3),status='OK'))
        print(stats[-1],flush=True)
    out_csv('01_ingest_to_lake','ingest.csv',stats); out_json('01_ingest_to_lake','metadata.json',{'mode':dataset_mode(),'rows':sum(r['rows_in'] for r in stats)})
finally: s.stop()
