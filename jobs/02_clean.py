from common import *
from rules import normalize
from pyspark.sql import functions as F
from pyspark import StorageLevel
s=spark_session('02_clean'); summary=[]; sensitivity=[]; reasons=[]
try:
    for m,_ in MONTHS:
        start=time.perf_counter(); raw=s.read.parquet(str(DATA/'lake')).where((F.col('year')==2019)&(F.col('month')==m))
        grouped=raw.groupBy(*raw.columns).agg(F.count('*').alias('occurrences'))
        d=normalize(grouped).persist(StorageLevel.DISK_ONLY)
        try:
            valid=d.where(F.col('reject_reasons')==''); bad=d.where(F.col('reject_reasons')!='')
            n=d.agg(F.sum('occurrences').alias('total'),F.count('*').alias('unique')).first(); good=valid.count(); reject=bad.count(); dup=int(n.total-n.unique)
            assert n.total==good+reject+dup
            strict=valid.where(~(F.col('missing_brand')|F.col('missing_category_code')|F.col('missing_category_id')|F.col('missing_user_session')|F.col('zero_price')))
            def metric(x,weighted=False):
                w=F.col('occurrences') if weighted else F.lit(1)
                r=x.agg(F.coalesce(F.sum(w),F.lit(0)).alias('events'),F.coalesce(F.sum(F.when(F.col('event_type')=='purchase',F.col('price')*w).otherwise(0)),F.lit(0)).alias('purchase_value')).first()
                return int(r.events),str(r.purchase_value)
            for label,x,weighted in [('strict',strict,False),('balanced',valid,False),('keep_identical',valid,True)]:
                count,value=metric(x,weighted); sensitivity.append(dict(month=m,policy=label,events=count,purchase_value=value))
            for r in rows(bad.select(F.explode(F.split('reject_reasons',r'\|')).alias('reason')).groupBy('reason').count()): reasons.append(dict(month=m,**r))
            for name,x in [('events',valid.drop(*['raw_'+c for c in COLS],'_corrupt_record','reject_reasons','occurrences')),('rejected',bad),('duplicate_groups',d.where(F.col('occurrences')>1))]:
                x.drop('year','month').write.mode('overwrite').parquet(str(DATA/'clean'/name/'year=2019'/f'month={m}'))
            reread=s.read.parquet(str(DATA/'clean'/'events'/'year=2019'/f'month={m}')).count(); assert reread==good
            flags=valid.agg(*[F.coalesce(F.sum(F.col(c).cast('long')),F.lit(0)).alias(c) for c in ['missing_brand','missing_category_code','missing_category_id','missing_user_session','zero_price']]).first().asDict()
            summary.append(dict(month=m,input=int(n.total),duplicates=dup,rejected=reject,clean=good,**flags,seconds=round(time.perf_counter()-start,3),status='OK'))
            print(summary[-1],flush=True)
        finally: d.unpersist()
    out_csv('02_clean','summary.csv',summary); out_csv('02_clean','policy_comparison.csv',sensitivity)
    out_csv('02_clean','reject_reasons.csv',reasons,fieldnames=('month','reason','count'))
    out_json('02_clean','metadata.json',{'mode':dataset_mode(),'policy':'balanced','dedup':'identical parsed raw columns within month; not guaranteed duplicate business events'})
finally: s.stop()
