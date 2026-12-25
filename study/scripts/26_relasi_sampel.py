# baca !Sample_relation semua dataset dari berkas matriks lokal -> hasil/relasi_sampel.csv (tanpa unduhan)
import gzip,os,re,glob,pandas as pd
from concurrent.futures import ProcessPoolExecutor
def f(g):
    p=next(x for x in(f'ekst/{g}.txt.gz',f'../data/{g}.txt.gz') if os.path.exists(x));o=[];ids=[]
    with gzip.open(p,'rt',encoding='utf-8',errors='ignore') as h:
        for l in h:
            if l.startswith('!series_matrix_table_begin'): break
            if l.startswith('!Sample_geo_accession'): ids=[x.strip().strip('"') for x in l.split('\t')[1:]]
            if l.startswith('!Sample_') and re.search(r'reanaly',l,re.I): o+=[(g,i,x.strip().strip('"')) for i,x in zip(ids,l.split('\t')[1:]) if re.search('reanaly',x,re.I)]
            if l.startswith('!Series_') and re.search(r'reanaly|re-analy',l,re.I): o.append((g,'SERI',l.strip()[:300]))
    return o
if __name__=='__main__':
    K=set(open('hasil/tanpa_matriks.txt').read().split());S={'GSE44168'};G=[os.path.basename(x)[:-4] for x in glob.glob('cache/GSE*.pkl')];G=[g for g in G if g not in K and os.path.exists(f'ekst/{g}.txt.gz') or os.path.exists(f'../data/{g}.txt.gz')]
    with ProcessPoolExecutor(3) as e: R=pd.DataFrame([y for x in e.map(f,G) for y in x],columns=['gse','gsm','teks'])
    R.to_csv('hasil/relasi_sampel.csv',index=False);print(len(G),'dataset');R['jenis']=R.teks.str.extract(r'(Reanaly\w+ \w+)');print(R.groupby(['gse','jenis']).size().to_string())
    H=pd.read_csv('hasil/pindai.csv');H=H[H.b!='GSE44168'];ada=dict(zip(R.gsm,R.teks))
    H['taut']=[ (b in ada.get(a,'')) or (a in ada.get(b,'')) or a==b for a,b in zip(H.gsm_a,H.gsm_b)];print(H.groupby(['a','b']).taut.agg(['sum','size']))
    print(R[R.gsm=='SERI'].to_string())
