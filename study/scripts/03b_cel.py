# bandingkan file CEL mentah: hash intensitas dan waktu pindai
import re,gzip,hashlib,urllib.request as u,os,sys,struct
from concurrent.futures import ThreadPoolExecutor
def ambil(g):
    d=f'https://ftp.ncbi.nlm.nih.gov/geo/samples/{g[:-3]}nnn/{g}/suppl/'
    h=u.urlopen(d,timeout=60).read().decode();n=[x for x in re.findall(r'href="([^"/]+)"',h) if 'CEL' in x.upper()]
    if not n: return g,None,'tanpa CEL: '+str(re.findall(r'href="(GSM[^"]+)"',h))
    f=f'cel/{n[0]}'
    if not os.path.exists(f): open(f,'wb').write(u.urlopen(d+n[0],timeout=150).read())
    return g,gzip.open(f).read(),n[0]
def sidik(b):
    t=b.decode('latin1');u16=b.decode('utf-16-be','ignore')+b[1:].decode('utf-16-be','ignore')
    w=re.findall(r'\d\d/\d\d/\d\d \d\d:\d\d:\d\d',t[:200000])or re.findall(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ?',u16[:400000])or re.findall(r'\d{4}-\d\d-\d\dT[\d:]+',t[:200000])
    return hashlib.md5(b).hexdigest()[:10],w[:2],len(b)
import pandas as pd
def inten(b):
    import numpy as np
    i=b.find(b'[INTENSITY]')
    if b[:1]==b'@' :
        return np.array([1.0])
    if b[:4]==struct.pack('<i',64):
        r,c,n=struct.unpack('<iii',b[8:20]);p=20
        for _ in range(3): L=struct.unpack('<i',b[p:p+4])[0];p+=4+L
        p+=4+4+4+4
        return np.frombuffer(b,np.dtype([('m','<f4'),('s','<f4'),('p','<i2')]),n,p)['m']
    if b[0]==59:
        # Calvin: cari blok float intensitas terbesar lewat penanda nama kolom
        k='Intensity'.encode('utf-16-be');j=b.find(k,b.find(k)+len(k));j2=j+len(k)+1+4;nr=struct.unpack('>I',b[j2:j2+4])[0];j2+=4
        return np.frombuffer(b[j2:j2+4*nr],'>f4')
    return np.array([float(x.split()[2]) for x in b[i:].decode('latin1').splitlines()[3:] if len(x.split())==5])
P=sys.argv[1:];P=[x.split(':') for x in P]
with ThreadPoolExecutor(4) as ex: R={g:(b,n) for g,b,n in ex.map(ambil,sorted({y for x in P for y in x}))}
import numpy as np
for a,b in P:
    A,B=R[a],R[b]
    if A[0] is None or B[0] is None: print(a,b,A[1],B[1]);continue
    x,y=inten(A[0]),inten(B[0]);m=min(len(x),len(y));q=np.isfinite(x[:m])&np.isfinite(y[:m])
    print(a,A[1],sidik(A[0]),'|',b,B[1],sidik(B[0]),'| intensitas identik',float((x[:m]==y[:m]).mean()),'r',round(float(np.corrcoef(np.log2(x[:m][q].clip(1)),np.log2(y[:m][q].clip(1)))[0,1]),4) if m>10 else 'NA')
