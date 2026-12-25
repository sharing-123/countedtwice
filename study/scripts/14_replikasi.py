# A7 (eksploratif): rancangan 4.1b pada pasangan duplikat lain; label tingkat pasien
import warnings;warnings.filterwarnings('ignore')
import os,sys
for v in('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'): os.environ[v]='2'
import pandas as pd,numpy as np
from geo import annot
from sklearn.linear_model import LogisticRegression as LR
from sklearn.svm import SVC
from sklearn.metrics import roc_auc_score as auc
nama=sys.argv[1];a,b,gpl={'hp':('GSE113439','GSE53408','GPL6244'),'dcm':('GSE17800','GSE19303','GPL570'),'kawasaki':('GSE63881','GSE73463',None)}[nama]
def muat(g):
    X,T=pd.read_pickle(f'cache/{g}.pkl');X=X[~X.index.duplicated()]
    if X.max().max()>50: X=np.log2(X.clip(lower=0)+1)
    if gpl:
        n=annot(gpl);X=X.loc[X.index.intersection(n.index)];X=X.loc[X.mean(axis=1).sort_values(ascending=False).index];s=n[X.index];X=X[~s.duplicated().values];X.index=n[X.index].values
    return X,pd.Series(T)[X.columns]
X,TX=muat(a);Y,TY=muat(b);H=pd.read_csv('hasil/pindai.csv');m=H[(H.a==a)&(H.b==b)].set_index('gsm_b').gsm_a
if nama=='hp': kx=~TX.str.contains('ontrol');ky=~TY.str.contains('ontrol')
if nama=='dcm': Y=Y[[c for c in Y if c in m.index]];TY=TY[Y.columns];kx=TX.str.startswith('DCM');ky=TY.str.startswith('DCM')
if nama=='kawasaki': kx=TX.str.contains('A');ky=TY.str.contains('A')
print(nama,'latih',len(kx),int(kx.sum()),'uji',len(ky),int(ky.sum()),'label konflik',int((kx[m[Y.columns.intersection(m.index)]].values!=ky[Y.columns.intersection(m.index)].values).sum()),TX.iloc[:2].tolist(),TY.iloc[-2:].tolist())
pas=lambda T:T.str.extract(r'(\d+)')[0].values if nama=='kawasaki' else T.index.values # pengenal orang
yt,w=kx.values,ky.values;g=X.index.intersection(Y.index);z=lambda M:((M.T-M.mean(axis=1).values)/(M.std(axis=1).values+1e-9));A=z(X.loc[g]).values;B=z(Y.loc[g]).values
pos={s:i for i,s in enumerate(X.columns)};asal=np.array([pos.get(m.get(s),-1) for s in Y.columns]);pt=pas(TX);pu=np.where(asal>=0,pt[asal],'-')
print('gen/probe',len(g),'berpasangan',(asal>=0).sum(),'orang',len(set(pu)-{'-'}))
r=np.random.default_rng(20261225);n=len(w);model=lambda k:LR(C=.1,max_iter=300) if k=='logistik' else SVC()
def fold():
    if nama=='kawasaki':
        U=np.unique(pu[pu!='-']);return np.isin(pu,r.choice(U,len(U)//2,False))
    i=np.zeros(n,bool)
    for c in(0,1): h=np.where((asal>=0)&(w==c))[0];i[r.choice(h,len(h)//2,False)]=True
    return i
def wauc(w,s,v):
    P=v[:,w];N=v[:,~w];c=(s[w][:,None]>s[~w][None])+.5*(s[w][:,None]==s[~w][None]);return ((P@c)*N).sum(1)/(P.sum(1)*N.sum(1))
if nama=='kawasaki': # bootstrap orang
    U=np.unique(pu);q=np.searchsorted(U,pu);V=np.stack([np.bincount(r.choice(len(U),len(U)),minlength=len(U))[q] for _ in range(2000)]).astype(float)
else: V=np.stack([np.bincount(np.r_[r.choice(np.where(w)[0],w.sum()),r.choice(np.where(~w)[0],(~w).sum())],minlength=n) for _ in range(2000)]).astype(float)
V=np.r_[np.ones((1,n)),V];T={k:[] for k in('logistik','svm')};out=[]
for _ in range(500):
    i=fold();o=(asal>=0)&~i;tr=np.where(~np.isin(pt,pu[o]))[0]
    d=np.abs(A[tr][yt[tr]].mean(0)-A[tr][~yt[tr]].mean(0));f=r.choice(np.argsort(-d)[:300],10,False);ya=yt.copy();ya[tr]=r.permutation(yt[tr]);fr=r.choice(len(g),2000,False);row={};lo=r.permutation(w[o])
    for k in T:
        s=model(k).fit(A[tr][:,f],yt[tr]).decision_function(B[:,f]);t=np.stack([wauc(w[i],s[i],V[:,i]),wauc(w[o],s[o],V[:,o])]);T[k].append(t);row[k+'_ada'],row[k+'_tidak']=t[:,0]
        s=model(k).fit(A[tr][:,fr],ya[tr]).decision_function(B[:,fr]);l=ya[asal][i];row[f'acak_{k}_ada']=auc(l,s[i]) if 0<l.sum()<len(l) else np.nan;row[f'acak_{k}_tidak']=auc(lo,s[o])
    out.append(row)
R=pd.DataFrame(out);R.to_csv(f'hasil/replikasi_{nama}.csv',index=False);J=[]
for k in T:
    t=np.nanmean(np.array(T[k]),0);x=t[0]-t[1];l,h=np.nanquantile(x[1:],[.025,.975]);J.append(dict(pasangan=f'{a}/{b}',model=k,ada=t[0,0],tidak=t[1,0],selisih=x[0],lo=l,hi=h,acak_ada=R[f'acak_{k}_ada'].mean(),acak_tidak=R[f'acak_{k}_tidak'].mean(),n_uji=int((asal>=0).sum())))
J=pd.DataFrame(J);J.to_csv(f'hasil/replikasi_{nama}_ringkas.csv',index=False);print(J.round(3).to_string())
