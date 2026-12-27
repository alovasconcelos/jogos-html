# monta o WAD enxuto (so o que o jogo usa) e o pacote de imagens em alta
import glob,os,pickle,gzip,re,struct;from used import *
NEW=pickle.load(open('new_lumps.pkl','rb'));out=[]
SC=[n for a,b in sw for n in(a,b)]
use=[t for t in T if t[0] in ut];pn=sorted({p for t in use for _,_,p in t[3]});rm={p:i for i,p in enumerate(pn)}
tx=b'';of=[];b0=4+4*len(use)
for n,w,h,ps in use:
    of.append(b0+len(tx));tx+=n.encode().ljust(8,b'\0')+struct.pack('<ihhih',0,w,h,0,len(ps))+b''.join(struct.pack('<hhhhh',x,y,rm[p],1,0) for x,y,p in ps)
TEX=struct.pack('<i',len(use))+b''.join(struct.pack('<i',o) for o in of)+tx
PNL=struct.pack('<i',len(pn))+b''.join(PN[p].encode().ljust(8,b'\0') for p in pn)
def add(n,d): out.append((n,d))
i=0;L=W.L;skip=re.compile(r'^(D_(RUNNIN|STALKS|COUNTD|BETWEE|DOOM|THE_DA|SHAWN|DDTBLU|IN_CIT|DEAD|STLKS2|THEDA2|DOOM2|DDTBL2|RUNNI2|DEAD2|STLKS3|ROMERO|SHAWN2|MESSAG|COUNT2|DDTBL3|AMPIE|THEDA3|ADRIAN|MESSG2|ROMER2|TENSE|SHAWN3|OPENIN|EVIL|ULTIMA|READ_M|DM2TTL|DM2INT)|DP|BOSS|ENDOOM|DEHACKED|M_|CWILV|STCFN|HELP|AMMNUMX|COLORMAP|.*_START|.*_END|TEXTURE\d|PNAMES|FREEDOOM)')
keepM={'M_LSLEFT','M_LSCNTR','M_LSRGHT','M_THERML','M_THERMM','M_THERMR','M_THERMO','M_SKULL1','M_SKULL2'}
add('PLAYPAL',W.get('PLAYPAL'));add('DEURUIM',b'Useless Bytes Project')
s0,s1=W.ix['S_START'],W.ix['S_END'];p0,p1=W.ix['P_START'],W.ix['P_END'];f0,f1=W.ix['F_START'],W.ix['F_END']
for i,(n,d) in enumerate(L):
    if n=='PLAYPAL' or s0<=i<=s1 or p0<=i<=p1 or f0<=i<=f1 or n in NEW or (skip.match(n) and n not in keepM): continue
    add(n,d)
for n,d in NEW.items(): add(n,d)
add('TEXTURE1',TEX);add('PNAMES',PNL)
add('S_START',b'');[add(n,d) for n,d in L[s0+1:s1] if d];add('S_END',b'')
add('P_START',b'');[add(PN[p],W.get(PN[p])) for p in pn];add('P_END',b'')
add('F_START',b'');[add(n,W.get(n)) for n in fl if n in uf];add('F_END',b'')
body=bytearray();dr=b'';seen={}
for n,d in out:
    k=(d if len(d)>64 else (n,d))
    if k in seen and len(d)>64: o=seen[k]
    else:
        body+=b'\0'*(-len(body)%4);o=12+len(body);body+=d;seen[k]=o
    dr+=struct.pack('<ii',o,len(d))+n.encode().ljust(8,b'\0')
body+=b'\0'*(-len(body)%4);wad=struct.pack('<4sii',b'IWAD',len(out),12+len(body))+bytes(body)+dr;open('deuruim.wad','wb').write(wad)
names={n for n,_ in out};B=bytearray();I=b'';c=0
for f in sorted(glob.glob('hr/*.webp')+glob.glob('hrt/*.webp')):
    n=os.path.basename(f)[:-5].replace('^','\\')
    if n[0]=='S' and n[2:] not in names: continue
    d=open(f,'rb').read();I+=n.encode().ljust(12,b'\0')+struct.pack('<II',len(B),len(d));B+=d;c+=1
open('alta.bin','wb').write(struct.pack('<I',c)+I+B)
g=gzip.compress(wad,9);open('deuruim.wad.gz','wb').write(g);print(len(out),len(wad)/1e6,'gz',len(g)/1e6,'alta',c,len(B)/1e6)
