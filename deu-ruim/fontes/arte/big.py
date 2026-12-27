from genspr import *
U=Up('rrdb.onnx',2);os.makedirs('big',exist_ok=True)
for n in ['HEADC1','HEADA1','TROOE1','TROOG1','TROOF1','SARGF1','SPOSE1','POSSE1','BOSSG1','CYBRE1','CYBRF1','SHTGA0','SHTFA0','SHTFB0','BAL1A0','PLAYE1']:
    f='hr/S_'+n+'.webp'
    if not os.path.exists(f): print('falta',n);continue
    im=np.array(Image.open(f).convert('RGBA'));im=np.pad(im,((8,8),(8,8),(0,0)));r=U(im[...,:3]);A=cv2.GaussianBlur(cv2.resize(im[...,3],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC).astype(np.float32),(0,0),3);A=np.clip((A-127)*2.5+127,0,255).astype(np.uint8)
    o=Image.fromarray(np.dstack([r,A]));o=o.resize((o.width//2,o.height//2),Image.LANCZOS);o.save('big/'+n+'.png');print(n,o.size)
