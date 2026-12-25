# unduh series matrix eksternal; lewati SuperSeries dan yang menyatakan reanalisis
import pandas as pd,subprocess,gzip,os,re,urllib.request as u
from concurrent.futures import ThreadPoolExecutor
d=pd.read_csv('hasil/daftar_dataset.csv');d=d[~d.internal].sort_values('n')
def ok(f):
    try:
        with gzip.open(f) as h:
            while h.read(1<<22): pass
        return True
    except Exception: return False
def go(g):
    try: t=u.urlopen(f'https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={g}&targ=self&form=text&view=brief',timeout=60).read().decode('utf8','ignore')
    except Exception as e: t=''
    rel=';'.join(re.findall(r'!Series_relation = (?!BioProject)(.*)',t)).replace('\r','')
    if 'SuperSeries of' in rel: return g,'superseries',rel
    f=f'ekst/{g}.txt.gz'
    for _ in range(6):
        if os.path.exists(f) and ok(f): return g,'ok',rel
        subprocess.run(['curl','-sf','-C','-','--max-time','400','-o',f,f'https://ftp.ncbi.nlm.nih.gov/geo/series/{g[:-3]}nnn/{g}/matrix/{g}_series_matrix.txt.gz'])
    return g,'gagal',rel
with ThreadPoolExecutor(6) as ex, open('hasil/unduh.csv','w',encoding='utf8') as o:
    for g,s,r in ex.map(go,d.gse): o.write(f'{g},{s},"{r}"\n');o.flush()
x=pd.read_csv('hasil/unduh.csv',header=None);print(x[1].value_counts().to_dict())
