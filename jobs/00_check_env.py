from common import *
import sys, platform, psutil, subprocess
s=spark_session('00_check_env')
try:
    p=DATA/'_env_check'; s.range(1000).write.mode('overwrite').parquet(str(p)); assert s.read.parquet(str(p)).count()==1000
    out_json('00_check_env','environment.json',dict(python=sys.version,os=platform.platform(),java=subprocess.getoutput('java -version'),spark=s.version,logical_cores=os.cpu_count(),ram_gib=round(psutil.virtual_memory().total/2**30,2),master=s.sparkContext.master,driver_memory=s.sparkContext.getConf().get('spark.driver.memory'),shuffle=s.conf.get('spark.sql.shuffle.partitions'),timezone=s.conf.get('spark.sql.session.timeZone'),mode=dataset_mode()))
finally: s.stop()
