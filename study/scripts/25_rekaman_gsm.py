# periksa rekaman GSM: apakah pemakaian ulang disebut di tingkat sampel? -> hasil/rekaman_gsm.csv
import pandas as pd,re,urllib.request,time
from concurrent.futures import ThreadPoolExecutor
H=pd.read_csv('hasil/pindai.csv');H=H[H.b!='GSE44168'];Q=[]
for (a,b),x in H.groupby(['a','b']):
    if len(x)<3: continue
    for r in x.iloc[[0,len(x)//2,-1]].itertuples(): Q+=[(a,b,a,r.gsm_a,r.gsm_b),(a,b,b,r.gsm_b,r.gsm_a)]
def f(q):
    a,b,s,g,h=q
    for i in range(4):
        try:
            t=urllib.request.urlopen(f'https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={g}&targ=self&form=text&view=brief',timeout=30).read().decode('utf8','ignore')
            if '!Sample_series_id' in t: break
        except Exception: t=''
        time.sleep(3)
    lain=b if s==a else a
    return dict(a=a,b=b,seri=s,gsm=g,sama=g==h,seri_id=' '.join(re.findall(r'!Sample_series_id = (\S+)',t)),relasi=' | '.join(re.findall(r'!Sample_relation = (.+)',t)),sebut_lain=lain in t or (h in t and g!=h),reanalisis=bool(re.search(r'reanaly|re-analy|previously|same sample|also (in|used)',t,re.I)),ok=bool(t))
with ThreadPoolExecutor(3) as e: R=pd.DataFrame(list(e.map(f,Q)))
R.to_csv('hasil/rekaman_gsm.csv',index=False);print(R.to_string())
