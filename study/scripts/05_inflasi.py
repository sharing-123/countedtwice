# seberapa besar AUC menggelembung: validasi di GSE62646 (duplikat) vs dataset independen, 200 signature kandidat
import warnings;warnings.filterwarnings('ignore')
from geo import *
from sklearn.linear_model import LogisticRegression as LR
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier as RF
from sklearn.metrics import roc_auc_score as auc
z=lambda X:X.sub(X.mean(axis=1),axis=0).div(X.std(axis=1)+1e-9,axis=0).fillna(0)
S={}
X,P=genes('GSE59867','GPL6244');k=(P['samples collection'].str.contains('1st day')|(P['hf progression']=='stable CAD')).values;S['latih']=(X.loc[:,k],(P['hf progression']!='stable CAD').values[k])
X,P=genes('GSE62646','GPL6244');k=P['collection of blood samples'].str.contains('admission').values;S['62646 duplikat']=(X.loc[:,k],(P['cardiovascular disease state']=='STEMI').values[k])
X,P=genes('GSE48060','GPL570');S['48060']=(X,(P['disease status']!='normal control').values)
X,P=genes('GSE60993','GPL6884');k=P.disease.str.contains('ST-elev|control').values;S['60993']=(X.loc[:,k],(~P.disease.str.contains('control')).values[k])
g=sorted(set.intersection(*[set(X.index) for X,_ in S.values()]));Z={n:(z(X.loc[g]),y) for n,(X,y) in S.items()};r=np.random.default_rng(0)
Xt,yt=Z['latih'];d=(Xt.loc[:,yt].mean(axis=1)-Xt.loc[:,~yt].mean(axis=1)).abs();pool=d.nlargest(300).index.to_numpy()
M={'logistik':lambda:LR(C=.1,max_iter=500),'SVM-RBF':lambda:SVC(),'RF':lambda:RF(80,random_state=0)}
from sklearn.model_selection import cross_val_predict
rows=[]
for tipe in('asli',):
  for i in range(60):
    f=r.choice(pool if tipe=='asli' else np.array(g),10,False);y=yt if tipe=='asli' else r.permutation(yt)
    for m,mk in M.items():
        c=mk().fit(Xt.loc[f].T.values,y);s=lambda n:(c.predict_proba(Z[n][0].loc[f].T.values)[:,1] if m!='SVM-RBF' else c.decision_function(Z[n][0].loc[f].T.values))
        cv=cross_val_predict(mk(),Xt.loc[f].T.values,y,cv=5,method='predict_proba' if m!='SVM-RBF' else 'decision_function');cv=cv[:,1] if cv.ndim>1 else cv
        row=dict(tipe=tipe,model=m,CV=auc(y,cv))
        if tipe=='asli':
            for n in list(Z)[1:]: row[n]=auc(Z[n][1],s(n))
        rows.append(row)
R=pd.DataFrame(rows);R.to_csv('hasil/inflasi_internal.csv',index=False);print(R[R.tipe=='asli'].drop(columns='tipe').groupby('model').median().round(3))
a=R[R.tipe=='asli'];print('fraksi signature AUC>=0.8:',{c:round((a[c]>=.8).mean(),2) for c in['CV','62646 duplikat','48060','60993']})
