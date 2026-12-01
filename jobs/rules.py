from pyspark.sql import functions as F
from common import COLS, EVENTS

def normalize(d):
    # Raw fields preserved separately in rejected output; normalize without guessing identifiers.
    for c in COLS: d=d.withColumn('raw_'+c,F.col(c))
    for c in COLS: d=d.withColumn(c,F.when(F.length(F.trim(c))>0,F.trim(c)))
    d=d.withColumn('event_time',F.when(F.col('event_time').rlike(r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} UTC$'),F.to_timestamp(F.regexp_replace('event_time',' UTC$',''),'yyyy-MM-dd HH:mm:ss')))
    for c in ['product_id','category_id','user_id']:
        d=d.withColumn(c,F.when(F.col(c).rlike(r'^\d+$'),F.col(c).cast('long')))
    d=d.withColumn('price',F.when(F.col('price').rlike(r'^[+-]?\d+(\.\d{1,2})?$'),F.col('price').cast('decimal(18,2)')))
    for c in ['event_type','brand','category_code']: d=d.withColumn(c,F.lower(c))
    tests={
        'CSV_MALFORMED':F.col('_corrupt_record').isNotNull(),
        'TIME_INVALID':F.col('event_time').isNull(),
        'TIME_OUT_OF_MONTH':(F.year('event_time')!=F.col('year'))|(F.month('event_time')!=F.col('month')),
        'EVENT_INVALID':F.col('event_type').isNull()|~F.col('event_type').isin(EVENTS),
        'PRODUCT_INVALID':F.col('product_id').isNull()|(F.col('product_id')<=0),
        'USER_INVALID':F.col('user_id').isNull()|(F.col('user_id')<=0),
        'PRICE_INVALID':F.col('price').isNull(), 'PRICE_NEGATIVE':F.col('price')<0}
    for c in ['category_id','brand','category_code','user_session']:
        if c=='category_id': d=d.withColumn(c,F.when(F.col(c)>0,F.col(c)))
        d=d.withColumn('missing_'+c,F.col(c).isNull())
    d=d.withColumn('zero_price',F.coalesce(F.col('price')==0,F.lit(False)))
    d=d.withColumn('reject_reasons',F.concat_ws('|',*[F.when(v,F.lit(k)) for k,v in tests.items()]))
    return d.withColumn('event_date',F.to_date('event_time')).withColumn('event_hour',F.hour('event_time')).withColumn('event_dow',F.dayofweek('event_time'))
