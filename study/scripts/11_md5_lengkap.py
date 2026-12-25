# A6: MD5 CEL semua pasangan; hash saja, bisa dilanjutkan
import time,pandas as pd,re,gzip,hashlib,urllib.request as u,urllib.error,sys,json,os,threading
from concurrent.futures import ThreadPoolExecutor
H=pd.read_csv('hasil/pindai.csv');H=H[H.a.isin(['GSE59867','GSE17800','GSE113439'])]
F='hasil/md5_lengkap.json';M=json.load(open(F)) if os.path.exists(F) else {k:v for k,v in json.load(open('hasil/md5.json')).items() if 'TANPA' not in v[0]}
L=threading.Lock()
def md(g):
    if g in M: return
    d=f'https://ftp.ncbi.nlm.nih.gov/geo/samples/{g[:-3]}nnn/{g}/suppl/'
    for k in range(40):
        try:
            h=u.urlopen(d,timeout=40).read().decode();n=[x for x in re.findall(r'href="(GSM[^"/]+)"',h) if 'cel' in x.lower()]
            v=[hashlib.md5(gzip.decompress(u.urlopen(d+n[0],timeout=120).read())).hexdigest(),n[0]] if n else ['TANPA BERKAS','']
            with L: M[g]=v;json.dump(M,open(F,'w'))
            return
        except Exception as e: err=repr(e)[:80];time.sleep(min(20*2**k,300))
    print(g,err)
with ThreadPoolExecutor(3) as ex: list(ex.map(md,sorted(set(H.gsm_a)|set(H.gsm_b))))
H['md5_a']=[M.get(g,['?'])[0] for g in H.gsm_a];H['md5_b']=[M.get(g,['?'])[0] for g in H.gsm_b];H['cel_a']=[M.get(g,['',''])[1] for g in H.gsm_a];H['cel_b']=[M.get(g,['',''])[1] for g in H.gsm_b]
H['md5']=['tidak tersedia' if len(a)<32 or len(b)<32 else 'sama' if a==b else 'beda' for a,b in zip(H.md5_a,H.md5_b)]
H.to_csv('hasil/md5_lengkap.csv',index=False);print(H.groupby(['a','b']).md5.value_counts().to_string())
