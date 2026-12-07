from common import *
from rules import normalize
from pyspark.sql import functions as F
s=spark_session('02a_profile_raw')
try:
    d=s.read.parquet(str(DATA/'lake'))
    missing=[F.sum(F.when(F.col(c).isNull()|(F.trim(c)==''),1).otherwise(0)).alias('missing_'+c) for c in COLS]
    out_csv('02a_profile_raw','missing_by_month.csv',rows(d.groupBy('year','month').agg(F.count('*').alias('rows'),*missing).orderBy('month')))
    out_csv('02a_profile_raw','event_types.csv',rows(d.groupBy('month','event_type').count().orderBy('month','event_type')))
    n=normalize(d)
    errors=n.where(F.col('reject_reasons')!='').select('month',F.explode(F.split('reject_reasons',r'\|')).alias('reason'))
    out_csv('02a_profile_raw','raw_rule_counts.csv',rows(errors.groupBy('month','reason').count().orderBy('month','reason')),fieldnames=('month','reason','count'))
finally: s.stop()
