from pathlib import Path
import csv, random, argparse, os
from datetime import datetime,timedelta
ap=argparse.ArgumentParser(); ap.add_argument('--rows',type=int,default=3000); a=ap.parse_args()
root=Path(os.environ.get('PROJECT_ROOT',Path(__file__).resolve().parents[1]/'demo_out')).resolve(); raw=root/'data'/'raw'; raw.mkdir(parents=True,exist_ok=True)
if any(raw.glob('*.csv')) and not (raw/'SYNTHETIC.txt').exists(): raise SystemExit('Refusing to overwrite real data')
(raw/'SYNTHETIC.txt').write_text('Synthetic demo only; not Kaggle data.',encoding='utf-8')
rng=random.Random(42); cols='event_time event_type product_id category_id category_code brand price user_id user_session'.split()
for m,abbr in [(10,'Oct'),(11,'Nov'),(12,'Dec')]:
    with (raw/f'2019-{abbr}.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(cols)
        for i in range(a.rows):
            group=i//4; step=i%4; dt=datetime(2019,m,1)+timedelta(seconds=group*19+step); ev=['view','cart','purchase','remove_from_cart'][step]; product=100+group%100; price=f'{(product%31+1)*.55:.2f}'; row=[dt.strftime('%Y-%m-%d %H:%M:%S UTC'),ev,product,1487580000000000000+product%4,'cosmetics.demo' if group%4 else '', 'DemoBrand'+str(group%9) if group%7 else '',price,1000+group%123,f'demo-{m}-{group}']
            if i%101==0: row[6]='-1.00'
            if i%113==0: row[8]=''
            if i%127==0: row[6]='0.00'
            if i%149==0: row[0]='bad_time'
            w.writerow(row)
            if i%97==0: w.writerow(row)
print(root)
