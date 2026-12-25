# A10: bandingkan awalan terdekompresi berkas CEL per pasangan
import pandas as pd,re,json,os,time,zlib,hashlib,threading,urllib.request as u
from concurrent.futures import ThreadPoolExecutor
N=196608;F='hasil/awalan.json';M=json.load(open(F)) if os.path.exists(F) else {};L=threading.Lock();os.makedirs('cel_awal',exist_ok=True)
H=pd.read_csv('hasil/pindai.csv');H=H[H.a.isin(['GSE59867','GSE17800','GSE113439'])]
try: K={k:v[1] for k,v in json.load(open('hasil/md5_lengkap.json')).items() if v[1]}
except Exception: K={}
def amb(g):
    if g in M: return
    d=f'https://ftp.ncbi.nlm.nih.gov/geo/samples/{g[:-3]}nnn/{g}/suppl/'
    for k in range(12):
        try:
            n=K.get(g) or [x for x in re.findall(r'href="(GSM[^"/]+)"',u.urlopen(d,timeout=30).read().decode()) if 'cel' in x.lower()][0]
            r=u.urlopen(u.Request(d+n,headers={'Range':f'bytes=0-{N-1}'}),timeout=60);b=r.read();t=zlib.decompressobj(31).decompress(b);open(f'cel_awal/{g}.bin','wb').write(t)
            q=re.findall(r'\d\d/\d\d/\d\d \d\d:\d\d:\d\d',t[:20000].decode('latin1')) or re.findall(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d',(t[:60000][::1].replace(b'\0',b'')).decode('latin1'))
            with L: M[g]=[n,len(t),int(r.headers['Content-Range'].split('/')[1]),q[0] if q else ''];json.dump(M,open(F,'w'))
            return
        except Exception as e: err=repr(e)[:90];time.sleep(min(5*2**k,60))
    print(g,err,flush=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(amb,[g for p in zip(H.gsm_a,H.gsm_b) for g in p]))
def cmp(a,b):
    if a not in M or b not in M: return 'tidak tersedia',0
    x,y=[open(f'cel_awal/{g}.bin','rb').read() for g in(a,b)];n=min(len(x),len(y));return ('identik' if x[:n]==y[:n] else 'beda'),n
R=[cmp(a,b) for a,b in zip(H.gsm_a,H.gsm_b)];H['awalan']=[r[0] for r in R];H['bita']=[r[1] for r in R]
for s in'ab': H['pindai_'+s]=[M.get(g,['']*4)[3] for g in H['gsm_'+s]];H['cel_'+s]=[M.get(g,['']*4)[0] for g in H['gsm_'+s]]
H.to_csv('hasil/awalan_cel.csv',index=False);print(H.groupby(['a','b']).awalan.value_counts().to_string());print('bita min',H.bita[H.bita>0].min())
