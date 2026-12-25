# A5: doppelgangR (outlierFinder ekspresi) ditulis ulang di Python. argv: bagian ke-, dari-
import os
for v in('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'): os.environ[v]='1'
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np,itertools,sys
from scipy import stats,optimize
def combat(X,n1): # ComBat parametrik (Johnson 2007), tanpa kovariat, dua batch
    X=X.astype('f8');N=X.shape[1];idx=[np.arange(n1),np.arange(n1,N)];nb=[len(i) for i in idx]
    X=X[np.all([X[:,i].std(1)>0 for i in idx],0)]
    B=np.stack([X[:,i].mean(1) for i in idx]);al=(np.array(nb)/N)@B
    v=sum(((X[:,i]-b[:,None])**2).sum(1) for i,b in zip(idx,B))/N;s=np.sqrt(v)[:,None];Z=(X-al[:,None])/s;O=np.empty_like(Z)
    for i,n in zip(idx,nb):
        z=Z[:,i];g=z.mean(1);d=z.var(1,ddof=1);gb=g.mean();t2=g.var(ddof=1);m=d.mean();s2=d.var(ddof=1);a=(2*s2+m*m)/s2;b=(m*s2+m**3)/s2;gs,ds=g.copy(),d.copy();q=(z**2).sum(1);sz=z.sum(1)
        for _ in range(500):
            gn=(t2*n*g+ds*gb)/(t2*n+ds);ss=q-2*gn*sz+n*gn**2;dn=(.5*ss+b)/(n/2+a-1)
            c=max(np.max(np.abs(gn-gs)/np.abs(gs)),np.max(np.abs(dn-ds)/ds));gs,ds=gn,dn
            if c<1e-4: break
        O[:,i]=(z-gs[:,None])/np.sqrt(ds)[:,None]
    return O*s+al[:,None]
def logpdf(y,p): # sama dengan scipy.stats.t, lewat scipy.special supaya cepat
    from scipy.special import gammaln,stdtr
    xi,om,al,nu=p[0],np.exp(p[1]),p[2],np.exp(p[3]);z=(np.asarray(y,float)-xi)/om;w=al*z*np.sqrt((nu+1)/(nu+z*z));F=np.atleast_1d(stdtr(nu+1,w));k=F<1e-290
    with np.errstate(divide='ignore'): G=np.log(F)
    if k.any(): G[k]=stats.t.logcdf(np.atleast_1d(w)[k],nu+1)
    r=np.log(2)-np.log(om)+gammaln((nu+1)/2)-gammaln(nu/2)-.5*np.log(nu*np.pi)-(nu+1)/2*np.log1p(z*z/nu)+G
    return r if np.ndim(y) else float(r[0])
def fit(y): # skew-t Azzalini; MLE dari beberapa titik awal pada data terstandar
    m,s=y.mean(),y.std();u=(y-m)/s;K=lambda n:u if len(u)<=n else np.quantile(u,(np.arange(n)+.5)/n)
    def f(p,w): return -logpdf(w,p).mean() if abs(p[1])<8 and abs(p[2])<200 and -1<p[3]<12 else 1e6
    o=dict(maxiter=1500,xatol=1e-4,fatol=1e-8);k=K(2000);best=None
    for a0 in(-2.,2.): # dua titik awal pada kisi kasar, lalu diperhalus pada kisi penuh
        r=optimize.minimize(f,[-np.sign(a0)*.7,.1,a0,np.log(10)],args=(k,),method='Nelder-Mead',options=o)
        if best is None or r.fun<best.fun: best=r
    if len(u)>2000: q=best.x;best=optimize.minimize(f,q,args=(K(20000),),method='Nelder-Mead',options=dict(o,initial_simplex=np.vstack([q]+[q+.05*(np.abs(q[i])+.1)*np.eye(4)[i] for i in range(4)])))
    p=best.x;return np.array([m+s*p[0],p[1]+np.log(s),p[2],p[3]])
def sf(x,p): # ekor atas lewat integrasi numerik
    from scipy.integrate import quad
    om=np.exp(p[1]);h=lambda t:np.exp(logpdf(x+om*t/(1-t),p))*om/(1-t)**2
    return quad(h,0,1,limit=200,epsabs=0,epsrel=1e-6)[0]
def ambang(p,q):
    lo=p[0];hi=lo+np.exp(p[1])
    while sf(hi,p)>q and hi<1e4: hi=lo+(hi-lo)*2
    g=np.exp(p[1])
    while sf(lo,p)<q: lo-=g;g*=1.5 # kemencengan negatif: ambang di bawah parameter lokasi
    return optimize.brentq(lambda x:np.log(sf(x,p)+1e-300)-np.log(q),lo,hi) if hi<1e4 else np.inf
def korel(A,B):
    Y=combat(np.c_[A,B],A.shape[1]);z=lambda M:(lambda D:D/np.sqrt((D**2).sum(0)))(M-M.mean(0));n=A.shape[1];return z(Y[:,:n]).T@z(Y[:,n:])
def cari(A,B,bonf=.5):
    C=korel(A,B);T=np.arctanh(np.clip(C,-1,1-1e-15));p=fit(T.ravel());c=ambang(p,bonf/T.size);return C,T>c,np.tanh(c)
def main():
    k,K=int(sys.argv[1]),int(sys.argv[2]);d=pd.read_csv('hasil/daftar_dataset.csv').set_index('gse')
    ada=[g for g in d.index if os.path.exists(f'cache/{g}.pkl')];tugas=[(pl,a,b) for pl,l in d.loc[ada].groupby('platform').groups.items() for a,b in itertools.combinations(sorted(l),2)]
    AC=[('GPL6244','GSE113439','GSE53408'),('GPL6244','GSE59867','GSE62646'),('GPL570','GSE17800','GSE19303'),('GPL570','GSE71226','GSE97320')]
    if K==1: tugas=AC
    f=f'hasil/doppel/bagian_{k if K>1 else 99}.csv';sudah=set();out=[]
    import glob
    for h in glob.glob('hasil/doppel/*.csv'):
        if os.path.getsize(h)>5: q=pd.read_csv(h);q=q[q.gsm_a!='GAGAL'];sudah|=set(zip(q.a,q.b))
    if os.path.exists(f): o=pd.read_csv(f);o=o[o.gsm_a!='GAGAL'];out=o.values.tolist()
    simpan=lambda:pd.DataFrame(out,columns='platform a b gsm_a gsm_b r ambang n_uji'.split()).to_csv(f,index=False)
    C={}
    def baca(g):
        if g not in C:
            if len(C)>8: C.pop(next(iter(C)))
            x=pd.read_pickle(f'cache/{g}.pkl')
            if x is not None:
                X=x[0]
                if X.max().max()>50: X=np.log2(X.clip(lower=0)+1)
                x=X[~X.index.duplicated()]
            C[g]=x
        return C[g]
    for i,(pl,a,b) in enumerate(tugas):
        if i%K!=k or (a,b) in sudah: continue
        A,B=baca(a),baca(b)
        if A is None or B is None: continue
        j=A.index.intersection(B.index)
        if len(j)<3000: continue
        try:
            R,h,c=cari(A.loc[j].values[::3],B.loc[j].values[::3]);w=np.argwhere(h)
            if len(w)==0: out.append([pl,a,b,'','',np.nan,c,h.size])
            for x,y in w: out.append([pl,a,b,A.columns[x],B.columns[y],R[x,y],c,h.size])
        except Exception as e: out.append([pl,a,b,'GAGAL',repr(e)[:80],np.nan,np.nan,0])
        simpan()
    simpan();print('selesai',k,len(out))
if __name__=='__main__':
    if len(sys.argv)>2: main()
    else: # uji: pasangan acuan
        import time
        for a,b in(('GSE113439','GSE53408'),('GSE59867','GSE62646'),('GSE71226','GSE97320')):
            t=time.time();A,B=[pd.read_pickle(f'cache/{g}.pkl')[0] for g in(a,b)];j=A.index.intersection(B.index);R,h,c=cari(A.loc[j].values[::3],B.loc[j].values[::3]);print(a,b,R.shape,'ditandai',h.sum(),'ambang r',round(c,4),'detik',round(time.time()-t,1))
