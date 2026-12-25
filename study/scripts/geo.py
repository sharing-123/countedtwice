import gzip,pandas as pd,numpy as np,os
D='../data/'
def load(g):
    pk=D+g+'.pkl'
    if os.path.exists(pk): return pd.read_pickle(pk)
    m={};rows=0
    with gzip.open(D+g+'.txt.gz','rt',encoding='utf-8',errors='ignore') as f:
        for l in f:
            if l.startswith('!series_matrix_table_begin'):break
            if l.startswith('!Sample_'):
                v=[x.strip().strip('"') for x in l.rstrip('\n').split('\t')];k=v[0][8:]
                if k.startswith('char'):
                    for i,x in enumerate(v[1:]):
                        if ': ' in x: a,b=x.split(': ',1); m.setdefault(a,{})[i]=b
                elif k in('title','geo_accession','platform_id','source_name_ch1'): m[k]=dict(enumerate(v[1:]))
        X=pd.read_csv(f,sep='\t',index_col=0,comment='!',low_memory=False)
    P=pd.DataFrame(m).sort_index();P.index=P.geo_accession
    X=X.apply(pd.to_numeric,errors='coerce').astype('float32')
    if X.max().max()>50: X=np.log2(X.clip(lower=0)+1)
    X.index=X.index.astype(str);P=P.loc[X.columns]
    pd.to_pickle((X,P),pk);return X,P
def annot(gpl):
    with gzip.open(D+gpl+'.annot.gz','rt',encoding='utf-8',errors='ignore') as f:
        for l in f:
            if l.startswith('!platform_table_begin'):break
        a=pd.read_csv(f,sep='\t',index_col=0,comment='!',low_memory=False,usecols=['ID','Gene symbol'])
    a.index=a.index.astype(str); a=a['Gene symbol'].dropna(); return a[~a.str.contains('///')]
def genes(g,gpl):
    X,P=load(g);a=annot(gpl);X=X.loc[X.index.intersection(a.index)];o=X.mean(axis=1).sort_values(ascending=False).index
    X=X.loc[o];s=a[X.index];X=X[~s.duplicated().values];X.index=a[X.index].values;return X,P
