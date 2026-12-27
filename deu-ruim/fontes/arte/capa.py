import cv2,numpy as np,sys
from PIL import Image,ImageFilter,ImageDraw,ImageFont,ImageEnhance
B=lambda n:Image.open('big/'+n+'.png').convert('RGBA')
def cena(w,h,itens,hz,gun=None,logo=None,ubp=None,seed=2,sky_z=1.):
    r=np.random.default_rng(seed)
    s=Image.open('hrt/T_SKY3.webp').convert('RGB');sh=int(hz*1.34*sky_z);s=s.resize((int(sh*s.width/s.height),sh),Image.LANCZOS)
    c=Image.new('RGB',(w,h));n=s.width;x=(w//2-n//2)%n-n
    while x<w: c.paste(s,(x,hz-int(sh*.93)));x+=n
    a=np.array(c.filter(ImageFilter.GaussianBlur(w/700))).astype(np.float32)
    # chao em perspectiva
    f=cv2.cvtColor(cv2.imread('hrt/F_RROCK09.webp'),cv2.COLOR_BGR2RGB)
    f=f.astype(np.float32);yy,xx=np.mgrid[hz:h,0:w].astype(np.float32);z=(h*.42)/(yy-hz+6);u=(xx-w/2)*z/(h*.42)*128*1.2;v=z*128*1.3
    g=cv2.remap(f,np.mod(u,127),np.mod(v,127),cv2.INTER_LINEAR);k=np.clip((yy-hz)/(h-hz),0,1)[...,None]
    g=g*(.28+.75*k)*np.array([1.25,.66,.5]);a[hz:]=g*np.clip(k*5,0,1)+a[hz:hz+1]*(1-np.clip(k*5,0,1))*.5
    # clarao atras do bicho grande
    Y,X=np.mgrid[0:h,0:w].astype(np.float32);cx,cy,rr=itens[0][1]*w,(itens[0][2]-.22)*h,.46*min(w,h*1.2);d=np.exp(-(((X-cx)/rr)**2+((Y-cy)/rr)**2)*2.1)[...,None];a+=d*np.array([255,120,34])*.82
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA')
    for n,px,py,ph,fl,fog in itens:
        p=B(n);H=int(ph*h);p=p.resize((int(p.width*H/p.height),H),Image.LANCZOS)
        if fl:p=p.transpose(Image.FLIP_LEFT_RIGHT)
        q=np.array(p).astype(np.float32);al=q[...,3:]/255;yy=np.linspace(0,1,H)[:,None,None];q[...,:3]=q[...,:3]*(1.12-.4*yy)*np.array([1.08,.95,.88])
        # contraluz nas bordas
        e=np.clip(al[...,0]-cv2.GaussianBlur(np.roll(al[...,0],(max(2,H//90),0),(0,1)),(0,0),H/130+.5),0,1)[...,None];q[...,:3]+=e*np.array([255,150,60])*.9
        q[...,:3]=q[...,:3]*(1-fog)+np.array([150,26,14])*fog;p=Image.fromarray(np.clip(q,0,255).astype(np.uint8))
        X0,Y0=int(px*w-p.width/2),int(py*h-H)
        if not n.startswith('HEAD'):
            t=Image.new('L',(w,h));ImageDraw.Draw(t).ellipse((X0-p.width*.04,Y0+H-H*.07,X0+p.width*1.04,Y0+H+H*.05),fill=190);im.paste((14,2,2),(0,0),t.filter(ImageFilter.GaussianBlur(H*.018)))
        im.alpha_composite(p,(max(0,X0),max(0,Y0)),(max(0,-X0),max(0,-Y0)))
    # brasas
    e=Image.new('RGBA',(w,h));d=ImageDraw.Draw(e)
    for _ in range(int(w*h/9000)):
        x,y,q=r.random()*w,r.random()*h,r.random()**3*min(w,h)/260+.8;d.ellipse((x-q,y-q*1.5,x+q,y+q*1.5),fill=(255,int(120+110*r.random()),50,int(90+150*r.random())))
    im=Image.alpha_composite(im,e.filter(ImageFilter.GaussianBlur(.7)))
    if gun:
        gx,gh,gy=gun;p=B('SHTGA0');fl=B('SHTFB0');H=int(gh*h);z=H/p.height;p=p.resize((int(p.width*z),H),Image.LANCZOS)
        q=np.array(p).astype(np.float32);q[...,:3]=q[...,:3]*np.array([1.15,.92,.8]);p=Image.fromarray(np.clip(q,0,255).astype(np.uint8));im.alpha_composite(p,(int(gx*w-p.width/2),int(gy*h-H))) if gy*h-H+p.height<=h else im.alpha_composite(p.crop((0,0,p.width,h-int(gy*h-H))),(int(gx*w-p.width/2),int(gy*h-H)))
    a=np.array(im.convert('RGB')).astype(np.float32);v=1-.62*np.clip((((X-w/2)/(w*.62))**2+((Y-h*.52)/(h*.66))**2)-.35,0,1)[...,None];a*=v;a=np.clip(a,0,255)
    im=Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    if logo:
        L=Image.open('logo_jogo.png').convert('RGBA');L=L.crop(L.getbbox());lw=int(logo[2]*w);L=L.resize((lw,int(lw*L.height/L.width)),Image.LANCZOS);x,y=int(logo[0]*w-lw/2),int(logo[1]*h)
        t=Image.new('L',(w,h));t.paste(L.getchannel('A'),(x,y));im.paste((10,0,0),(0,0),t.filter(ImageFilter.GaussianBlur(lw/32)).point(lambda v:min(255,int(v*.85))));im.alpha_composite(L,(x,y))
    if ubp:
        U=Image.open('logo.png');uw=int(ubp[2]*w);U=U.resize((uw,int(uw*U.height/U.width)),Image.LANCZOS);x,y=int(ubp[0]*w),int(ubp[1]*h)
        if len(ubp)>3: im.paste((0,0,0),(x-uw//14,y-uw//22,x+uw+uw//14,y+U.height+uw//22))
        im.alpha_composite(U,(x,y))
    return im.convert('RGB')
M=[('CYBRE1',.5,.845,.545,0,.06),('TROOG1',.155,.80,.28,0,.14),('HEADA1',.825,.80,.345,0,.03),('SARGF1',.285,.93,.31,0,0)]
if __name__=='__main__':
    P='/home/claude/port/'
    cena(1600,1600,M,1060,(.55,.25,1.03),(.5,.03,.50),(.725,.915,.24,1)).save(P+'capa-deu-ruim.png')
    T=[('CYBRE1',.5,.93,.60,0,.06),('TROOG1',.20,.86,.36,0,.12),('HEADA1',.79,.74,.42,0,.03),('SARGF1',.315,.98,.40,0,0)]
    cena(1712,960,T,672,None,(.5,.02,.29),(.145,.91,.13),sky_z=1.1).save('titulo.png')
