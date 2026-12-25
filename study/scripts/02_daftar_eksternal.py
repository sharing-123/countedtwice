# daftar dataset GEO kardiovaskular manusia, HANYA metadata; tidak mengunduh ekspresi
import json,time,urllib.request as u,urllib.parse as p,pandas as pd,re,os
B='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
def get(x):
    for i in range(4):
        try: return json.load(u.urlopen(B+x,timeout=60))
        except Exception as e: err=e;time.sleep(3)
    raise err
q='("myocardial infarction"[Title] OR "coronary"[Title] OR "heart failure"[Title] OR "cardiomyopathy"[Title] OR "atrial fibrillation"[Title] OR "atherosclerosis"[Title] OR "atherosclerotic"[Title] OR "carotid"[Title] OR "aortic"[Title] OR "pulmonary arterial hypertension"[Title] OR "pulmonary hypertension"[Title] OR "Kawasaki"[Title] OR "STEMI"[Title] OR "failing"[Title]) AND "Homo sapiens"[Organism] AND "gse"[Entry Type] AND "expression profiling by array"[DataSet Type] AND 6:2000[Number of Samples]'
r=get('esearch.fcgi?db=gds&retmode=json&retmax=1000&term='+p.quote(q))['esearchresult'];ids=r['idlist'];print('hasil',r['count'])
rows=[]
for i in range(0,len(ids),150):
    s=get('esummary.fcgi?db=gds&retmode=json&id='+','.join(ids[i:i+150]))['result'];time.sleep(.5)
    for k in s['uids']: x=s[k];rows.append((x['accession'],int(x['n_samples']),x['gpl'],x['pdat'],' '.join(map(str,x.get('pubmedids',[]))),x['title']))
d=pd.DataFrame(rows,columns='gse n gpl tanggal pmid judul'.split());d=d[~d.gpl.str.contains(';')];d['platform']='GPL'+d.gpl
internal={re.sub(r'(-GPL\d+)?\.txt\.gz','',f) for f in os.listdir('../data') if f.startswith('GSE')};d['internal']=d.gse.isin(internal)
c=d.groupby('platform').gse.transform('size');d=d[c>=2];d.to_csv('hasil/daftar_dataset.csv',index=False)
e=d[~d.internal];print('memenuhi syarat',len(d),'internal',d.internal.sum(),'eksternal',len(e),'sampel',e.n.sum());print(d.groupby('platform').agg(n=('gse','size'),internal=('internal','sum')).sort_values('n',ascending=False).head(12))
g=d.groupby('platform').internal.agg(['size','sum']);print('pasangan total',int((g['size']*(g['size']-1)/2).sum()),'pasangan internal',int((g['sum']*(g['sum']-1)/2).sum()))
