import struct,numpy as np
class Wad:
    def __init__(s,p):
        d=s.d=open(p,'rb').read();_,n,o=struct.unpack('<4sii',d[:12]);s.L=[]
        for i in range(n):
            a,b,c=struct.unpack('<ii8s',d[o+i*16:o+i*16+16]);s.L.append((c.split(b'\0')[0].decode('latin1').upper(),d[a:a+b]))
        s.ix={}
        for i,(nm,_) in enumerate(s.L): s.ix[nm]=i
        pp=s.get('PLAYPAL');s.pal=np.frombuffer(pp[:768],np.uint8).reshape(256,3) if pp else None
    def get(s,n): return s.L[s.ix[n]][1] if n in s.ix else None
    def names(s,a,b):
        i=s.ix[a];j=s.ix[b];return [n for n,d in s.L[i+1:j] if len(d)]
def patch(d):
    w,h,l,t=struct.unpack('<4h',d[:8]);img=np.zeros((h,w),np.int16)-1
    for x in range(w):
        p=struct.unpack('<I',d[8+x*4:12+x*4])[0]
        while d[p]!=255:
            y,n=d[p],d[p+1];q=np.frombuffer(d[p+3:p+3+n],np.uint8);e=min(h,y+n)
            if y<h: img[y:e,x]=q[:e-y]
            p+=n+4
    return img,l,t
def rgba(img,pal):
    o=np.zeros(img.shape+(4,),np.uint8);m=img>=0;o[m,:3]=pal[img[m]];o[m,3]=255;return o
def mkpatch(img,l,t):
    h,w=img.shape;cols=[];off=8+4*w;hd=struct.pack('<4h',w,h,l,t);body=b'';offs=[]
    for x in range(w):
        offs.append(off+len(body));y=0;c=img[:,x]
        while y<h:
            if c[y]<0: y+=1;continue
            e=y
            while e<h and c[e]>=0 and e-y<128: e+=1
            body+=bytes([y,e-y,0])+c[y:e].astype(np.uint8).tobytes()+b'\0';y=e
        body+=b'\xff'
    return hd+b''.join(struct.pack('<I',o) for o in offs)+body
