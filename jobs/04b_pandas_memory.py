from common import *
import sys, subprocess, psutil, argparse, statistics, tempfile
ap=argparse.ArgumentParser(); ap.add_argument('--quick',action='store_true'); ap.add_argument('--limit-gb',type=float,default=0); a=ap.parse_args(); records=[]; job='04b_pandas_memory'+(f'/limit_{a.limit_gb:g}gb' if a.limit_gb else '')
for n in ([1] if a.quick else [1,2,3]):
    expected=None
    for engine in ['spark','pandas_projected','pandas_all']:
        runs=[]
        for i in range(1 if a.quick else 3):
            with tempfile.TemporaryFile(mode='w+t',encoding='utf-8') as f:
                p=subprocess.Popen([sys.executable,str(CODE/'jobs'/'memory_worker.py'),engine,str(n)],stdout=f,stderr=f); proc=psutil.Process(p.pid); peak=0; status='OK'
                while p.poll() is None:
                    try: family=[proc]+proc.children(recursive=True)
                    except psutil.Error: family=[]
                    rss=0
                    for child in family:
                        try: rss+=child.memory_info().rss
                        except psutil.Error: pass
                    peak=max(peak,rss)
                    if a.limit_gb and peak>a.limit_gb*2**30:
                        status='OVER_LIMIT'
                        for child in reversed(family):
                            try: child.kill()
                            except psutil.Error: pass
                        break
                    time.sleep(.05)
                p.wait(); f.seek(0); text=f.read(); (RESULTS/job).mkdir(parents=True,exist_ok=True); (RESULTS/job/f'{engine}_{n}_{i}.log').write_text(text,encoding='utf-8')
                if status=='OK' and p.returncode!=0: status='ERROR'
                value=None
                if status=='OK':
                    for line in reversed(text.splitlines()):
                        try:
                            candidate=json.loads(line)
                        except json.JSONDecodeError:
                            continue
                        if isinstance(candidate,dict) and {'signature','seconds','events'} <= candidate.keys():
                            value=candidate
                            break
                    if value is None:
                        status='ERROR_NO_JSON' 
                if value:
                    if expected is None: expected=value['signature']
                    assert value['signature']==expected,(engine,n)
                runs.append(dict(status=status,peak_gib=peak/2**30,seconds=value['seconds'] if value else None,events=value['events'] if value else None))
        ok=[r for r in runs if r['status']=='OK']; records.append(dict(engine=engine,months=n,status='OK' if len(ok)==len(runs) else '|'.join(sorted(set(r['status'] for r in runs))),peak_gib=round(statistics.median(r['peak_gib'] for r in runs),4),median_seconds=round(statistics.median(r['seconds'] for r in ok),4) if ok else '',events=ok[0]['events'] if ok else '',runs=json.dumps(runs)))
        out_csv(job,'memory.csv',records); print(records[-1],flush=True)
