import os
import sys

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
from pathlib import Path
import os, json, csv, time
ROOT = Path(os.environ.get('PROJECT_ROOT', Path(__file__).resolve().parents[1])).resolve()
DATA, RESULTS = ROOT/'data', ROOT/'results'
CODE = Path(os.environ.get('PROJECT_CODE_ROOT',Path(__file__).resolve().parents[1])).resolve()
MONTHS = [(10,'Oct'),(11,'Nov'),(12,'Dec')]
COLS = 'event_time event_type product_id category_id category_code brand price user_id user_session'.split()
EVENTS = ['view','cart','remove_from_cart','purchase']
def spark_session(name, cores=None):
    from pyspark.sql import SparkSession
    (RESULTS/'spark_events').mkdir(parents=True,exist_ok=True)
    return (SparkSession.builder.appName(name).master('local[%s]' % (cores or os.getenv('SPARK_CORES','2')))
        .config('spark.driver.memory',os.getenv('SPARK_DRIVER_MEMORY','3g'))
        .config('spark.sql.shuffle.partitions',os.getenv('SPARK_SHUFFLE','16'))
        .config('spark.sql.session.timeZone','UTC').config('spark.sql.ansi.enabled','false')
        .config('spark.sql.adaptive.enabled','true').config('spark.sql.csv.parser.columnPruning.enabled','false')
        .config('spark.eventLog.enabled','true').config('spark.eventLog.dir',(RESULTS/'spark_events').as_uri())
        .config('spark.sql.parquet.compression.codec','snappy').getOrCreate())
def csv_input(s,path):
    from pyspark.sql.types import StructType, StructField, StringType
    schema=StructType([StructField(c,StringType(),True) for c in COLS+['_corrupt_record']])
    return s.read.option('header',True).option('mode','PERMISSIVE').option('columnNameOfCorruptRecord','_corrupt_record').schema(schema).csv(str(path))
def path_size(p):
    p=Path(p); return p.stat().st_size if p.is_file() else sum(x.stat().st_size for x in p.rglob('*') if x.is_file() and not x.name.startswith(('.', '_')))
def out_json(job,name,obj):
    p=RESULTS/job; p.mkdir(parents=True,exist_ok=True); (p/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
def out_csv(job,name,rows,*,fieldnames=None):
    p=RESULTS/job; p.mkdir(parents=True,exist_ok=True)
    if fieldnames is None:
        if not rows: return
        fieldnames=list(rows[0])
    with (p/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fieldnames); w.writeheader(); w.writerows(rows)
def rows(df): return [r.asDict(recursive=True) for r in df.collect()]
def save_table(df, name):
    df.write.mode('overwrite').parquet(str(DATA/'processed'/name)); out_csv('03_aggregate',name+'.csv',rows(df.orderBy(*df.columns[:1])))
def dataset_mode():
    marker=DATA/'raw'/'SYNTHETIC.txt'
    return 'SYNTHETIC' if marker.exists() else 'REAL_INPUT_UNVERIFIED_ORIGIN'
