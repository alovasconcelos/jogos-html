# gera fontes, logotipo e telas do DEU RUIM
import os,struct;from used import *;from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import cv2
Q=4;NEW={} # nome -> bytes do lump
def q(im,f,qual=88): im.save('hr/S_'+f+'.webp','WEBP',quality=qual,method=6,alpha_quality=90)
def grad(w,h,st):
    a=np.zeros((h,w,3),np.float32);y=np.linspace(0,1,h);
    for c in range(3): a[...,c]=np.interp(y,[s[0] for s in st],[s[1][c] for s in st])[:,None]
    return a
def topatch(rgba4,l=0,t=0): # versao 1x em 256 cores
    im=rgba4.resize((rgba4.width//Q,rgba4.height//Q),Image.BOX);a=np.array(im).astype(int);p=W.pal.astype(int)
    d=((a[...,None,:3]-p[None,None])**2).sum(-1).argmin(-1).astype(np.int16);d[a[...,3]<110]=-1;return mkpatch(d,l,t)
def metal(mask,st,edge=(20,8,8),lw=3,sh=(0,3),noise=.10,seed=1):
    w,h=mask.size;m=np.array(mask).astype(np.float32)/255
    o=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(lw*2+1,)*2));s=np.zeros_like(o);s[sh[1]:,sh[0]:]=o[:h-sh[1],:w-sh[0]];
    ys=np.where(m.max(1)>.3)[0];y0,y1=(ys[0],ys[-1]+1) if len(ys) else (0,h)
    c=np.zeros((h,w,3),np.float32);c[y0:y1]=grad(w,y1-y0,st);c[y1:]=st[-1][1];c[:y0]=st[0][1]
    r=np.random.default_rng(seed);n=cv2.resize(r.random((h//5+2,w//5+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);c*=1-noise+noise*2*n[...,None]
    b=cv2.GaussianBlur(m,(0,0),1.6);dy=np.roll(b,1,0)-np.roll(b,-1,0);dx=np.roll(b,1,1)-np.roll(b,-1,1);c+=np.clip(-dy*1.2-dx*.5,-1,1)[...,None]*95*(m>.5)[...,None]
    A=np.maximum(o,s*.85);R=np.array(edge,np.float32)*(1-m[...,None])+c*m[...,None];return Image.fromarray(np.dstack([np.clip(R,0,255),A*255]).astype(np.uint8))
CH=[c for c in range(33,97)]+[ord(c) for c in 'ÀÁÂÃÇÉÊÍÓÔÕÚÜªº°']
def font(name,ttf,px,H,base,st,edge,lw,trk):
    f=ImageFont.truetype(ttf,px)
    for c in CH:
        s=chr(c);w=f.getlength(s)
        if w<=0: continue
        W1=max(2,int(np.ceil((w+trk)/Q)));im=Image.new('L',(W1*Q,H*Q));ImageDraw.Draw(im).text(((W1*Q-w)/2,base),s,255,f,anchor='ls')
        o=metal(im,st,edge,lw,(0,2),.06,c);n=name%c;q(o,n);NEW[n]=topatch(o)
Y=[(0,(255,232,150)),(.45,(246,178,52)),(.55,(214,120,24)),(1,(150,58,14))];G=[(0,(246,246,240)),(1,(196,200,196))]
font('STCFN%03d','fonts/RussoOne-Regular.ttf',33,10,34,G,(8,10,12),3,5)
font('BIG%03d','fonts/BlackOpsOne-Regular.ttf',50,16,50,Y,(28,10,6),4,6)
# numeros da barra de status e do fim de fase, no tamanho dos originais
def numero(n,ch,st,px,lw,W0=None,H0=None,edge=(16,6,6)):
    a,l,t=patch(W.get(n));h,w=a.shape;h=H0 or h;w=W0 or w;im=Image.new('L',(w*Q,h*Q));f=ImageFont.truetype('fonts/RussoOne-Regular.ttf',px)
    b=f.getbbox(ch,anchor='ls');g=Image.new('L',(b[2]-b[0]+4,max(4,b[3]-b[1]+4)));ImageDraw.Draw(g).text((2-b[0],2-b[1]),ch,255,f,anchor='ls')
    mw=w*Q-2*lw-1
    if g.width>mw: g=g.resize((mw,g.height),Image.LANCZOS)
    cap=f.getbbox('0',anchor='ls');top=(h*Q-(cap[3]-cap[1]))//2;y=top+(b[1]-cap[1])-2;im.paste(g,((w*Q-g.width)//2,max(0,y)))
    o=metal(im,st,edge,lw,(0,2),.05);q(o,n);NEW[n]=topatch(o,l,t)
V=[(0,(255,150,120)),(.35,(226,44,30)),(1,(120,6,10))];CZ=[(0,(170,170,166)),(1,(96,98,96))];AM=[(0,(255,240,150)),(1,(236,160,30))]
for i in range(10):
    numero('STTNUM%d'%i,str(i),V,60,4);numero('STYSNUM%d'%i,str(i),AM,24,2);numero('WINUM%d'%i,str(i),Y,50,4)
    if 2<=i<8: numero('STGNUM%d'%i,str(i),CZ,24,2)
numero('STTPRCNT','%',V,60,4);numero('STTMINUS','-',V,60,3);numero('WIPCNT','%',Y,50,4);numero('WICOLON',':',Y,50,3);numero('WIMINUS','-',Y,50,3)
# logotipo do jogo
def logo(w,h,fs,lead):
    im=Image.new('L',(w,h));d=ImageDraw.Draw(im);f=ImageFont.truetype('fonts/BlackOpsOne-Regular.ttf',fs)
    d.text((w/2,h/2-lead/2),'DEU',255,f,anchor='mm');d.text((w/2,h/2+lead/2),'RUIM',255,f,anchor='mm')
    m=np.array(im).astype(np.float32)/255;yy,xx=np.mgrid[0:h,0:w].astype(np.float32);k=1+.16*np.abs(xx-w/2)/(w/2) # letras crescem nas pontas
    m=cv2.remap(m,xx,(yy-h/2)/k+h/2,cv2.INTER_CUBIC);r=np.random.default_rng(7)
    # rachadura no meio
    path=[(w*.62,0)];
    while path[-1][1]<h: path.append((path[-1][0]+r.uniform(-.05,.035)*w,path[-1][1]+r.uniform(.05,.1)*h))
    cr=np.zeros((h,w),np.uint8);cv2.polylines(cr,[np.array(path,np.int32)],False,255,max(2,fs//34),cv2.LINE_AA)
    left=xx<np.interp(yy[:,0],[p[1] for p in path],[p[0] for p in path])[:,None];s=int(fs*.035);sh=np.roll(m,s,0);m=np.where(left,m,sh)*(1-cr/255.);return Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8))
RED=[(0,(255,226,150)),(.3,(255,150,50)),(.55,(224,60,26)),(1,(92,10,14))]
if __name__=='__main__':
    L=metal(logo(1200,760,330,262),RED,(18,6,6),12,(0,12),.05,3);L.save('logo_jogo.png')
    m=L.crop(L.getbbox());m=m.resize((112*Q,int(112*m.height/m.width)*Q),Image.LANCZOS);q(m,'M_DOOM',90);NEW['M_DOOM']=topatch(m,56,0)
    # barra de status com rotulos em portugues
    b=np.array(Image.open('/tmp/S_STBAR.webp').convert('RGB'));mk=np.zeros(b.shape[:2],np.uint8)
    for x0,x1,y0,y1 in((22,160,92,119),(212,380,90,119),(430,572,88,119),(752,932,90,119)): mk[y0:y1,x0:x1]=255
    c=cv2.inpaint(b,cv2.dilate((cv2.cvtColor(b,cv2.COLOR_RGB2GRAY)>105).astype(np.uint8)*255,np.ones((5,5)))&mk,5,cv2.INPAINT_TELEA);c[mk>0]=cv2.GaussianBlur(c,(0,0),3)[mk>0]
    im=Image.fromarray(c).convert('RGBA');f=ImageFont.truetype('fonts/RussoOne-Regular.ttf',23)
    def lab(im,s,x,y):
        t=Image.new('L',im.size);ImageDraw.Draw(t).text((x,y),s,255,f,anchor='mm');im.alpha_composite(metal(t,[(0,(225,226,222)),(1,(150,152,150))],(14,14,14),2,(0,2),.05))
    lab(im,'MUNIÇÃO',92,106);lab(im,'SAÚDE',300,106);lab(im,'COLETE',832,106);q(im.convert('RGB'),'STBAR',90)
    
    if not os.path.exists('/tmp/S_STARMS.webp'): os.system('cp hr/S_STARMS.webp /tmp/')
    a=np.array(Image.open('/tmp/S_STARMS.webp').convert('RGB'));mk=np.zeros(a.shape[:2],np.uint8);mk[94:121,18:142]=255
    c=cv2.inpaint(a,cv2.dilate((cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)>95).astype(np.uint8)*255,np.ones((5,5)))&mk,5,cv2.INPAINT_TELEA);c[mk>0]=cv2.GaussianBlur(c,(0,0),3)[mk>0]
    a=Image.fromarray(c).convert('RGBA');lab(a,'ARMAS',78,107);q(a.convert('RGB'),'STARMS',90);im.save('/tmp/stbar2.png')
    import pickle;pickle.dump(NEW,open('new_lumps.pkl','wb'));print(len(NEW))
    s=Image.new('RGB',(1300,900),(60,50,50));x=y=0
    for n in NEW:
        g=Image.open('hr/S_'+n+'.webp').convert('RGBA')
        if x+g.width>1300:x=0;y+=68
        s.paste(g,(x,y),g);x+=g.width
    s.paste(im,(10,600));s.paste(a,(10,740),a);LL=L.resize((400,253));s.paste(LL,(700,640),LL);s.save('fontes.png')
