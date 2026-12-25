# pasangan sampel yang cocok antar dataset (sidik jari 1500 probe paling bervariasi)
from geo import *
def cocok(a,b):
    A,P=load(a);B,Q=load(b);A=A.dropna();B=B.dropna();ix=A.index.intersection(B.index);A=A.loc[ix].values;B=B.loc[ix].values
    t=np.argsort(-np.minimum(A.var(1),B.var(1)))[:1500];z=lambda M:(M-M.mean(1,keepdims=True))/(M.std(1,keepdims=True)+1e-9)
    n=A.shape[1];C=np.corrcoef(z(A[t]).T,z(B[t]).T)[:n,n:];j=C.argmax(0)
    s=np.sort(C,0);return pd.DataFrame({'gsm_a':P.index[j],'judul_a':P.title.values[j],'gsm_b':Q.index,'judul_b':Q.title.values,'r':C.max(0).round(4),'r_kedua':s[-2].round(4)})
for a,b in(('GSE59867','GSE62646'),('GSE71226','GSE97320')):
    d=cocok(a,b);d.to_csv(f'hasil/cocok_{a}_{b}.csv',index=False);k=d[d.r>.8];print(a,b,'cocok',len(k),'dari',len(d),'gsm_a unik',k.gsm_a.nunique());print(d.iloc[[0,1,20,45,97]].to_string() if len(d)>50 else d.to_string());print('tidak cocok:',d[d.r<=.8][['judul_b','r']].values.tolist())
