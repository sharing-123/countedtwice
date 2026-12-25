# 4.1b-d: pasien uji ada vs tidak ada di data latih, dataset uji sama (GSE62646)
import warnings;warnings.filterwarnings('ignore')
from geo import *
from sklearn.linear_model import LogisticRegression as LR
from sklearn.svm import SVC
from sklearn.metrics import roc_auc_score as auc
X,P=genes('GSE59867','GPL6244');Y,Q=genes('GSE62646','GPL6244');m=pd.read_csv('hasil/cocok_GSE59867_GSE62646.csv');m=m[m.r>.8].set_index('gsm_b').gsm_a
k=(P['samples collection'].str.contains('1st day')|(P['hf progression']=='stable CAD')).values;X=X.loc[:,k];yt=(P['hf progression']!='stable CAD').values[k]
q=Q['collection of blood samples'].str.contains('admission').values;Y=Y.loc[:,q];w=(Q['cardiovascular disease state']=='STEMI').values[q]
g=X.index.intersection(Y.index);z=lambda M:((M.T-M.mean(axis=1).values)/(M.std(axis=1).values+1e-9));A=z(X.loc[g]).values;B=z(Y.loc[g]).values
pos={s:i for i,s in enumerate(X.columns)};asal=np.array([pos.get(m.get(s),-1) for s in Y.columns]);print('uji',len(w),'berpasangan',(asal>=0).sum(),'latih',len(yt))
r=np.random.default_rng(20261225);N=500;out=[]
def fold():  # separuh pasien uji (terstratifikasi) masuk latih; pasangan sisanya dikeluarkan dari latih
    i=np.zeros(len(w),bool)
    for c in(0,1):
        a=np.where((asal>=0)&(w==c))[0];i[r.choice(a,len(a)//2,False)]=True
    return i
def model(n): return LR(C=.1,max_iter=300) if n=='logistik' else SVC()
for b in range(N):
    i=fold();o=(asal>=0)&~i;tr=np.setdiff1d(np.arange(len(yt)),asal[o])
    d=np.abs(A[tr][yt[tr]].mean(0)-A[tr][~yt[tr]].mean(0));f=r.choice(np.argsort(-d)[:300],10,False)
    ya=yt.copy();ya[tr]=r.permutation(yt[tr]);fr=r.choice(len(g),2000,False)
    row={}
    for n in('logistik','svm'):
        s=model(n).fit(A[tr][:,f],yt[tr]).decision_function(B[:,f]);row[n+'_ada']=auc(w[i],s[i]);row[n+'_tidak']=auc(w[o],s[o])
        s=model(n).fit(A[tr][:,fr],ya[tr]).decision_function(B[:,fr]);l=ya[asal]
        # label acak: sampel 'ada' dinilai thd label acak yang dipelajari; 'tidak' thd label acak baru
        row['acak_'+n+'_ada']=auc(l[i],s[i]) if 0<l[i].sum()<i.sum() else np.nan
        lo=r.permutation(w[o]);row['acak_'+n+'_tidak']=auc(lo,s[o])
    out.append(row)
R=pd.DataFrame(out);R.to_csv('hasil/kunci_4_1b.csv',index=False)
for n in('logistik','svm','acak_logistik','acak_svm'):
    d=R[n+'_ada']-R[n+'_tidak'];print(f"{n:14s} ada {R[n+'_ada'].mean():.3f} tidak {R[n+'_tidak'].mean():.3f} selisih {d.mean():.3f} 2.5-97.5p {d.quantile(.025):.3f} {d.quantile(.975):.3f}")
# IK95 bootstrap tingkat pasien: rerata skor antar ulangan tidak dipakai; bootstrap pasien uji di atas ulangan
