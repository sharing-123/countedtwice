# konfirmasi: MD5 berkas mentah untuk SEMUA sampel terjaring (di-hash saat diunduh, tidak disimpan)
import pandas as pd,re,gzip,hashlib,urllib.request as u,sys,io,os,json
from concurrent.futures import ThreadPoolExecutor
H=pd.read_csv('hasil/pindai.csv');lim=int(sys.argv[1]) if len(sys.argv)>1 else 99
H=H[~((H.a=='GSE71226'))]
if len(sys.argv)>2: H=H[H.a==sys.argv[2]]
H=pd.concat([x.sample(min(len(x),lim),random_state=1) for _,x in H.groupby(['a','b'])])
F='hasil/md5.json';M=json.load(open(F)) if os.path.exists(F) else {}
def md(g):
    if g in M: return
    try:
        d=f'https://ftp.ncbi.nlm.nih.gov/geo/samples/{g[:-3]}nnn/{g}/suppl/'
        try: h=u.urlopen(d,timeout=40).read().decode()
        except u.HTTPError as e:
            M[g]=['TANPA BERKAS',''];return
        n=[x for x in re.findall(r'href="(GSM[^"/]+)"',h) if re.search(r'cel|idat|txt',x,re.I)]
        if not n: M[g]=['TANPA BERKAS',''];return
        n=sorted(n,key=lambda x:'cel' not in x.lower())[0];M[g]=[hashlib.md5(gzip.decompress(u.urlopen(d+n,timeout=150).read())).hexdigest(),n]
    except Exception as e: print(g,repr(e)[:80])
import urllib.error;u.HTTPError=urllib.error.HTTPError
with ThreadPoolExecutor(6) as ex: list(ex.map(md,sorted(set(H.gsm_a)|set(H.gsm_b))))
json.dump(M,open(F,'w'))
H['md5']=[('sama' if M[a][0]==M[b][0] else 'beda') if a in M and b in M and 'TANPA' not in M[a][0]+M[b][0] else 'tidak tersedia' for a,b in zip(H.gsm_a,H.gsm_b)]
print(H.groupby(['a','b']).md5.value_counts().to_string())
for (a,b),x in H.groupby(['a','b']): print(a,b,x[['judul_a','judul_b','r','skor']].head(2).values.tolist())
