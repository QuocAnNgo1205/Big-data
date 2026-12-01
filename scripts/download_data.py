"""Optional official Kaggle CLI; download only selected files, never overwrite existing files."""
from pathlib import Path
import subprocess, sys, zipfile, tempfile
root=Path(__file__).resolve().parents[1]; raw=root/'data'/'raw'; raw.mkdir(parents=True,exist_ok=True)
if (raw/'SYNTHETIC.txt').exists(): raise SystemExit('Synthetic directory; use real project root.')
for name in ['2019-Oct.csv','2019-Nov.csv','2019-Dec.csv']:
    if (raw/name).exists(): continue
    with tempfile.TemporaryDirectory() as temp:
        subprocess.run(['kaggle','datasets','download','-d','mkechinov/ecommerce-events-history-in-cosmetics-shop','-f',name,'-p',temp],check=True)
        p=Path(temp)/name
        if p.exists(): p.replace(raw/name)
        else:
            zips=list(Path(temp).glob('*.zip')); assert len(zips)==1,zips
            with zipfile.ZipFile(zips[0]) as z, (raw/name).open('wb') as out:
                import shutil
                with z.open(name) as src: shutil.copyfileobj(src,out)
    print(name)
