import struct,glob,re;from wad import *
W=Wad(glob.glob('/home/claude/tools/fd/*/freedoom1.wad')[0]);SRC='/home/claude/src/doom-id/linuxdoom-1.10/'
nm=lambda b:b.split(b'\0')[0].decode('latin1').upper()
T=[]
PN=[nm(W.get('PNAMES')[4+i*8:12+i*8]) for i in range(struct.unpack('<i',W.get('PNAMES')[:4])[0])]
for tl in ('TEXTURE1','TEXTURE2'):
  d=W.get(tl)
  if not d: continue
  n,=struct.unpack('<i',d[:4])
  for i in range(n):
      o,=struct.unpack('<i',d[4+i*4:8+i*4]);w,h=struct.unpack('<hh',d[o+12:o+16]);k,=struct.unpack('<h',d[o+20:o+22])
      T.append((nm(d[o:o+8]),w,h,[struct.unpack('<hhh',d[o+22+j*10:o+28+j*10]) for j in range(k)]))
tn=[t[0] for t in T];fl=W.names('F_START','F_END')
ut=set();uf=set();ty=set()
for i,(m,_) in enumerate(W.L):
    if re.match(r'E\dM\d$',m):
        s=W.L[i+3][1]
        for k in range(0,len(s),30):
            for q in (4,12,20): ut.add(nm(s[k+q:k+q+8]))
        s=W.L[i+8][1]
        for k in range(0,len(s),26): uf|={nm(s[k+4:k+12]),nm(s[k+12:k+20])}
        s=W.L[i+1][1]
        for k in range(0,len(s),10): ty.add(struct.unpack('<h',s[k+6:k+8])[0])
an=re.findall(r'\{(true|false),\s*"(\w+)",\s*"(\w+)"',open(SRC+'p_spec.c').read())
for a,e,b in an:
    L,U=(tn,ut) if a=='true' else (fl,uf)
    if e in L and b in L:
        r=L[L.index(b):L.index(e)+1]
        if U&set(r): U|=set(r)
sw=[(a,b) for a,b in re.findall(r'\{"(\w+)",\s*"(\w+)"',open(SRC+'p_switch.c').read()) if a.startswith('SW')]
for a,b in sw:
    if a in tn: ut|={a,b}

ut|={'SKY1','SKY2','SKY3','SKY4',tn[0]};uf|={'FLOOR4_8','SFLR6_1','MFLR8_4','MFLR8_3','FLOOR7_2','F_SKY1'}
ut&=set(tn);uf&=set(fl)
def compose(t):
    nmx,w,h,ps=t;im=np.zeros((h,w),np.int16)-1
    for x,y,p in ps:
        a,_,_=patch(W.get(PN[p]));ph,pw=a.shape
        x0,x1,y0,y1=max(0,x),min(w,x+pw),max(0,y),min(h,y+ph)
        if x0<x1 and y0<y1:
            s=a[y0-y:y1-y,x0-x:x1-x];d=im[y0:y1,x0:x1];d[s>=0]=s[s>=0]
    return im
if __name__=='__main__': print(len(T),len(ut),len(fl),len(uf),sum(t[1]*t[2] for t in T if t[0] in ut)/1e6,'Mpx',len(ty),sum(np.prod(patch(W.get(n))[0].shape) for n in W.names('S_START','S_END'))/1e6)
