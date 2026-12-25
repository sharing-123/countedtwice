# 4.2: pindai semua pasangan pada platform sama (internal + eksternal); algoritme skor A = 04_detektor.py
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np,gzip,os,itertools,sys,time
from concurrent.futures import ThreadPoolExecutor
d=pd.read_csv('hasil/daftar_dataset.csv').set_index('gse');st=pd.read_csv('hasil/unduh.csv',header=None,index_col=0)[1]
os.makedirs('cache',exist_ok=True)
def baca(g):
    c=f'cache/{g}.pkl'
    if os.path.exists(c): return pd.read_pickle(c)
    f=f'ekst/{g}.txt.gz' if os.path.exists(f'ekst/{g}.txt.gz') else f'../data/{g}.txt.gz'
    try:
        with gzip.open(f,'rt',encoding='utf-8',errors='ignore') as h:
            t=[]
            for l in h:
                if l.startswith('!Sample_title'): t=[x.strip().strip('"') for x in l.rstrip('\n').split('\t')[1:]]
                if l.startswith('!series_matrix_table_begin'): break
            X=pd.read_csv(h,sep='\t',index_col=0,comment='!',low_memory=False)
        X=X.apply(pd.to_numeric,errors='coerce').astype('f4');X.index=X.index.astype(str);X=X.dropna(axis=1,how='all').dropna()
        r=(X,dict(zip(X.columns,t))) if len(X)>=3000 else None
    except Exception as e: r=None
    pd.to_pickle(r,c);return r
def rk(M):
    R=np.argsort(np.argsort(M,0),0).astype('f4');R-=R.mean(0);return R/np.sqrt((R**2).sum(0))
def main():
    pakai=[g for g in d.index if d.internal[g] or st.get(g)=='ok'];hasil=[];kosong=[];np_=0
    for pl,l in d.loc[pakai].groupby('platform').groups.items():
        l=sorted(l)
        with ThreadPoolExecutor(3) as ex: R={g:x for g,x in zip(l,ex.map(baca,l))}
        kosong+= [g for g in l if R[g] is None];R={g:x for g,x in R.items() if x is not None}
        if len(R)<2: continue
        base=R[max(R,key=lambda g:len(R[g][0]))][0].index;penuh=[g for g in R if len(R[g][0].index.intersection(base))>.9*len(base)];ix=base
        for g in penuh: ix=ix.intersection(R[g][0].index)
        K={g:rk(R[g][0].loc[ix].values[::3]) for g in penuh}
        for a,b in itertools.combinations(sorted(R),2):
            if a in K and b in K: A,B=K[a],K[b]
            else:
                j=R[a][0].index.intersection(R[b][0].index)
                if len(j)<3000: continue
                A,B=rk(R[a][0].loc[j].values[::3]),rk(R[b][0].loc[j].values[::3])
            np_+=1;C=A.T@B;j=C.argmax(0);r1=C.max(0);m=C.argmax(1)[j]==np.arange(C.shape[1]);C[j,range(C.shape[1])]=-1;r2=C.max(0);s=(1-r2)/(np.clip(1-r1,0,None)+1e-6)
            for i in np.where(m&(s>=2))[0]: ga,gb=R[a][0].columns[j[i]],R[b][0].columns[i];hasil.append((pl,a,b,ga,R[a][1].get(ga),gb,R[b][1].get(gb),round(float(r1[i]),5),round(float(s[i]),2)))
        print(pl,len(R),'dataset',flush=True)
    H=pd.DataFrame(hasil,columns='platform a b gsm_a judul_a gsm_b judul_b r skor'.split());H.to_csv('hasil/pindai.csv',index=False);open('hasil/tanpa_matriks.txt','w').write('\n'.join(kosong))
    print('dataset dipakai',len(pakai)-len(kosong),'tanpa matriks',len(kosong),'pasangan diuji',np_);G=H.groupby(['platform','a','b']).agg(n=('skor','size'),n6=('skor',lambda x:(x>=6).sum()),maks=('skor','max'),rmin=('r','min')).sort_values('n',ascending=False);print(len(G),'pasangan terjaring');print(G.head(45).to_string())
main()
