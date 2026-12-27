from genspr import *
def tile(im,p): return np.pad(im,((p,p),(p,p),(0,0)),mode='wrap')
def big(U,im,p=8):
    o=U(bleed(tile(im,p)));o=cv2.resize(o,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);q=p*2;return o[q:-q,q:-q]
if __name__=='__main__':
    U=Up(sys.argv[1],1);D=sys.argv[2]
    for n in sorted(uf):
        d=W.get(n);f=D+'/F_'+n+'.webp'
        if len(d)<4096 or os.path.exists(f): continue
        save(big(U,rgba(np.frombuffer(d[:4096],np.uint8).reshape(64,64).astype(np.int16),W.pal)),f,80)
    for t in T:
        f=D+'/T_'+t[0]+'.webp'
        if t[0] not in ut or os.path.exists(f): continue
        im=rgba(compose(t),W.pal);o=big(U,im)
        if (im[...,3]==0).any(): o=np.dstack([o,cv2.resize(alpha(tile(im,8)),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)[16:-16,16:-16]])
        save(o,f,80)
    print('ok')
