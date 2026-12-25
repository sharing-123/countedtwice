# Detektor: (A) array identik = rasio (1-r2)/(1-r1) pada korelasi Spearman seluruh probe, saling terbaik
#           (B) orang sama, waktu beda = sidik jari terpusat; hanya bila kedua dataset n>=20
import warnings;warnings.filterwarnings('ignore')
from geo import *
import itertools,sys
def rk(M): 
    R=np.argsort(np.argsort(M,0),0).astype('f4');R-=R.mean(0);return R/np.sqrt((R**2).sum(0))
def skor(A,B,ra_=None,rb_=None):
    n=A.shape[1];C=(rk(A[::3]) if ra_ is None else ra_).T@(rk(B[::3]) if rb_ is None else rb_)
    t=np.argsort(-np.minimum(A.var(1),B.var(1)))[:1500];z=lambda M:(M-M.mean(1,keepdims=True))/(M.std(1,keepdims=True)+1e-9)
    F=np.corrcoef(z(A[t]).T,z(B[t]).T)[:n,n:]
    def best(C):
        j=C.argmax(0);r1=C.max(0);D=C.copy();D[j,range(C.shape[1])]=-1;r2=D.max(0);mut=C.argmax(1)[j]==np.arange(C.shape[1]);return j,r1,r2,mut
    j,r1,r2,m=best(C);q,f1,f2,fm=best(F)
    return j,r1,(1-r2)/(np.clip(1-r1,0,None)+1e-6),m,q,f1,f2,fm
if __name__=='__main__':
    import pickle
    R={}
    for f in os.listdir(D):
        if f.startswith('GSE') and f.endswith('.pkl'):
            X,P=pd.read_pickle(D+f)
            if len(X)>5000: R[f[:-4]]=(X.dropna().astype('f4'),P)
    by={}
    for g,(X,P) in R.items(): by.setdefault(P.platform_id.iloc[0],[]).append(g)
    rows=[]
    for pl,l in by.items():
        if len(l)<2: continue
        base=R[max(l,key=lambda g:len(R[g][0]))][0].index
        for g in l:
            if len(R[g][0].index.intersection(base))<.5*len(base): print('indeks berbeda',g)
        full=[g for g in l if len(R[g][0].index.intersection(base))>.9*len(base)];ix0=base
        for g in full: ix0=ix0.intersection(R[g][0].index)
        K={g:(lambda V:(V,rk(V[::3])))(R[g][0].loc[ix0].values) for g in full}
        for a,b in itertools.combinations(sorted(l),2):
            A,B=R[a][0],R[b][0]
            if a in K and b in K: o=skor(K[a][0],K[b][0],K[a][1],K[b][1])
            else:
                ix=A.index.intersection(B.index)
                if len(ix)<3000: continue
                o=skor(A.loc[ix].values,B.loc[ix].values)
            j,r1,ra,m,q,f1,f2,fm=o
            for i in range(len(j)): rows.append((a,b,R[b][1].index[i],R[a][1].index[j[i]],r1[i],ra[i],m[i],R[a][1].index[q[i]],f1[i],f2[i],fm[i],min(A.shape[1],B.shape[1])))
    d=pd.DataFrame(rows,columns='a b gsm_b gsm_a r1 rasio mutual gsm_f f1 f2 fmut nmin'.split());d.to_csv('hasil/skor_internal.csv',index=False)
    T=((d.a=='GSE59867')&(d.b=='GSE62646')&(d.f1>.9))|((d.a=='GSE71226')&(d.b=='GSE97320')&d.gsm_b.isin(['GSM2561552','GSM2561553','GSM2561554']))
    print('pasangan',d.groupby(['a','b']).ngroups,'sampel diuji',len(d),'benar',T.sum())
    print('rasio benar min/median',d.rasio[T].min().round(2),d.rasio[T].median().round(1),'| bukan: 99p/maks',d.rasio[~T].quantile(.99).round(2),d.rasio[~T].max().round(2))
    print(d[~T].nlargest(6,'rasio')[['a','b','gsm_b','gsm_a','r1','rasio','mutual','f1']].to_string())
    for th in(2,3,4,5): k=(d.rasio>=th)&d.mutual;print('ambang',th,'sens',(k&T).sum()/T.sum(),'positif palsu',(k&~T).sum())
    u=d[d.nmin>=20];tu=T[u.index];print('B sidik jari n>=20: bukan benar maks',u.f1[~tu].max().round(3),'99.9p',u.f1[~tu].quantile(.999).round(3))
    sys.exit()
    X,P=R['GSE59867'];p=P.title.str.extract(r'Patient (\S+?),sampling (\d)');
    for t1,t2 in(('1','2'),('1','4'),('3','4')):
        i=np.where(p[1]==t1)[0];k=np.where(p[1]==t2)[0];_,_,_,_,q,f1,f2,fm=skor(X.values[:,i],X.values[:,k]);pa=p[0].values
        has=np.isin(pa[k],pa[i]);ok=pa[i][q]==pa[k];print('waktu',t1,t2,'n',has.sum(),{th:(round(((f1>th)&ok&fm)[has].mean(),2),int(((f1>th)&~ok&fm).sum())) for th in(.6,.7,.75,.8)})
