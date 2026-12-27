import os,sys;from used import *;from up import *;import up
from PIL import Image
def alpha(im):
    a=im[...,3].astype(np.float32);A=cv2.resize(a,None,fx=4,fy=4,interpolation=cv2.INTER_LINEAR);A=cv2.GaussianBlur(A,(0,0),2.3)
    return np.clip((A-118)*3.2+127,0,255).astype(np.uint8)
def do(U,im,pad=8):
    im=np.pad(im,((pad,pad),(pad,pad),(0,0)));o=np.dstack([U(bleed(im)),alpha(im)]);p=pad*4;return o[p:-p,p:-p]
def save(o,f,q=82):
    Image.fromarray(o).save(f+'.tmp','WEBP',quality=q,method=6,alpha_quality=70);os.rename(f+'.tmp',f)
UI=[n for n,_ in W.L if n.startswith(('STF','STT','STG','STY','STK','STB','STA','STP','STC','AMMN','M_SKULL','M_TH','M_LS','WISPLAT','WIURH','brdr'.upper())) ]
if __name__=='__main__':
    U=Up('rrdb.onnx',2)
    for n in UI+W.names('S_START','S_END'):
        f='hr/S_'+n.replace('\\','^')+'.webp'
        if os.path.exists(f): continue
        try: a=patch(W.get(n))[0]
        except Exception as e: print('x',n,e);continue
        if n.startswith(('STFB','STPB')) or a.size<=1 or (a>=0).sum()==0: continue
        save(do(U,rgba(a,W.pal)),f)
    for n in ('WIMAP0','WIMAP1','WIMAP2','VICTORY2','PFUB1','PFUB2'):
        f='hr/S_'+n+'.webp'
        if not os.path.exists(f): save(U(rgba(patch(W.get(n))[0],W.pal)[...,:3]),f,78)
    print('ok')
