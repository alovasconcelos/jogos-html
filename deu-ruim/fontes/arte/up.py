import numpy as np,cv2,onnxruntime as ort,time
class Up:
    def __init__(s,f,th=2):
        o=ort.SessionOptions();o.intra_op_num_threads=th;s.s=ort.InferenceSession(f,o,providers=['CPUExecutionProvider'])
    def __call__(s,rgb):  # uint8 h,w,3 -> x4
        x=rgb.astype(np.float32).transpose(2,0,1)[None]/255
        y=s.s.run(None,{'x':x})[0][0].transpose(1,2,0)
        return (np.clip(y,0,1)*255+.5).astype(np.uint8)
def bleed(im): # preenche o fundo com a cor vizinha
    c=im[...,:3].astype(np.float32);a=(im[...,3]>127).astype(np.float32)
    if a.sum()==0: return im[...,:3]
    out=c*a[...,None];w=a.copy()
    while w.min()==0:
        k=np.ones((3,3),np.float32);s=cv2.filter2D(out,-1,k,borderType=cv2.BORDER_CONSTANT);n=cv2.filter2D(w,-1,k,borderType=cv2.BORDER_CONSTANT);m=(w==0)&(n>0)
        if s.ndim==2: s=s[...,None]
        out[m]=s[m]/n[m][:,None];w[m]=1
    return np.clip(out,0,255).astype(np.uint8)
def upsprite(U,im,pad=8):
    im=np.pad(im,((pad,pad),(pad,pad),(0,0)));rgb=U(bleed(im));a=im[...,3].astype(np.float32)
    A=cv2.resize(a,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);A=cv2.GaussianBlur(A,(0,0),1.6)
    A=np.clip((A-127)*2.2+127,0,255).astype(np.uint8)
    o=np.dstack([rgb,A]);p=pad*4;return o[p:-p,p:-p]
