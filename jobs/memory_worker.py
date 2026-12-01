from common import *
import sys
from decimal import Decimal
engine,n=sys.argv[1],int(sys.argv[2]); p=DATA/'clean'/'events'; start=time.perf_counter()
if engine=='spark':
    from pyspark.sql import functions as F
    s=spark_session('E6_memory',2)
    try:
        d=s.read.parquet(str(p)).where(F.col('month').between(10,9+n)); result=d.groupBy('event_date','event_type').agg(F.count('*').alias('events'),F.sum(F.when(F.col('event_type')=='purchase',F.col('price')).otherwise(0)).alias('purchase_value')).collect(); signature=sorted((str(r[0]),str(r[1]),int(r[2]),str(Decimal(r[3]).quantize(Decimal('.01')))) for r in result)
    finally: s.stop()
else:
    import pandas as pd
    import pyarrow.dataset as ds
    cols=['event_date','event_type','price'] if engine=='pandas_projected' else None
    d=pd.read_parquet(p,columns=cols,filters=[('month','>=',10),('month','<=',9+n)])
    # Decimal converted to integer cents before aggregation; no binary-float error.
    d['value_cents']=[int(x*100) if t=='purchase' else 0 for x,t in zip(d['price'],d['event_type'])]
    g=d.groupby(['event_date','event_type'],observed=True)['value_cents'].agg(['size','sum']).reset_index(); signature=sorted((str(r[0])[:10],str(r[1]),int(r[2]),str((Decimal(int(r[3]))/100).quantize(Decimal('.01')))) for r in g.itertuples(index=False,name=None))
print(json.dumps(dict(seconds=time.perf_counter()-start,events=sum(r[2] for r in signature),signature=signature)))
