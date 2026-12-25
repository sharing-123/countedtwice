# IK95 bootstrap pasien untuk 4.1b, kurva dosis 4.1d; EKSPLORATIF: jumlah gen
import sys
src=open('06_kunci.py').read().split("for b in range(N):")[0];exec(src)
def wauc(w,s,v): # AUC berbobot; v: bobot (B x n)
    P=v[:,w];Nn=v[:,~w];c=(s[w][:,None]>s[~w][None])+.5*(s[w][:,None]==s[~w][None]);return np.einsum('bi,ij,bj->b',P,c,Nn)/(P.sum(1)*Nn.sum(1))
Bt=2000;n=len(w);V=np.stack([np.bincount(np.r_[r.choice(np.where(w)[0],w.sum()),r.choice(np.where(~w)[0],(~w).sum())],minlength=n) for _ in range(Bt)]).astype(float);V=np.r_[np.ones((1,n)),V]
def jalan(ng,nm,NN):
    T=[]
    for b in range(NN):
        i=fold();o=(asal>=0)&~i;tr=np.setdiff1d(np.arange(len(yt)),asal[o]);d=np.abs(A[tr][yt[tr]].mean(0)-A[tr][~yt[tr]].mean(0))
        f=r.choice(np.argsort(-d)[:300],ng,False) if ng<=300 else np.argsort(-d)[:ng]
        s=model(nm).fit(A[tr][:,f],yt[tr]).decision_function(B[:,f]);T.append(np.stack([wauc(w[i],s[i],V[:,i]),wauc(w[o],s[o],V[:,o])]))
    T=np.nanmean(np.array(T),0);x=T[0]-T[1];return T[0,0],T[1,0],x[0],np.nanquantile(x[1:],[.025,.975])
mode=sys.argv[1]
if mode=='utama':
    for nm in('logistik','svm'): print('4.1b',nm,'ada %.3f tidak %.3f selisih %.3f'%(lambda t:t[:3])(q:=jalan(10,nm,500)),'IK95',q[3].round(3))
if mode=='gen':
    for nm in('logistik','svm'):
        for ng in(3,50,300,2000): q=jalan(ng,nm,60);print('EKSPLORATIF',nm,'gen',ng,'ada %.3f tidak %.3f selisih %.3f'%q[:3],'IK95',q[3].round(3))
if mode=='dosis':
    for nm in('logistik','svm'):
        for ps in(0,.25,.5,.75,1):
            a=[];c=[]
            for b in range(200):
                i=np.zeros(n,bool)
                for k_ in(0,1): h=np.where((asal>=0)&(w==k_))[0];i[r.choice(h,round(ps*len(h)),False)]=True
                o=(asal>=0)&~i;tr=np.setdiff1d(np.arange(len(yt)),asal[o]);d=np.abs(A[tr][yt[tr]].mean(0)-A[tr][~yt[tr]].mean(0));f=r.choice(np.argsort(-d)[:300],10,False);t=asal>=0
                a.append(auc(w[t],model(nm).fit(A[tr][:,f],yt[tr]).decision_function(B[:,f])[t]))
                ya=r.permutation(yt);fr=r.choice(len(g),2000,False);l=ya[asal]
                if 0<l[t].sum()<t.sum(): c.append(auc(l[t],model(nm).fit(A[tr][:,fr],ya[tr]).decision_function(B[:,fr])[t]))
            print('4.1d',nm,'duplikat',ps,'label asli %.3f'%np.mean(a),'label acak %.3f'%np.mean(c))
