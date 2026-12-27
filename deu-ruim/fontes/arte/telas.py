from art import *;from up import Up;from genspr import save,do
import pickle
NEW=pickle.load(open('new_lumps.pkl','rb'))
def lum(im,n,ql=86): # im 1712x960 ou 1280x960: vira pagina 200 linhas (pixels altos)
    im=im.convert('RGB').resize((im.width,800),Image.LANCZOS);im.save('hr/S_'+n+'.webp','WEBP',quality=ql,method=6)
    c=im.crop(((im.width-1280)//2,0,(im.width+1280)//2,800)).resize((320,200),Image.BOX);p=c.quantize(palette=PALI,dither=Image.Dither.FLOYDSTEINBERG);NEW[n]=mkpatch(np.array(p).astype(np.int16),0,0)
PALI=Image.new('P',(1,1));PALI.putpalette(W.pal.tobytes())
lum(Image.open('titulo.png'),'TITLEPIC')
bg=Image.open('titulo.png').convert('RGB').filter(ImageFilter.GaussianBlur(22));bg=Image.fromarray((np.array(bg)*.30).astype(np.uint8))
R=lambda z:ImageFont.truetype('fonts/RussoOne-Regular.ttf',z);BO=lambda z:ImageFont.truetype('fonts/BlackOpsOne-Regular.ttf',z)
def tit(im,s,y,z=76):
    m=Image.new('L',im.size);ImageDraw.Draw(m).text((856,y),s,255,BO(z),anchor='mm');o=metal(m,Y,(28,10,6),6,(0,6),.05);im.paste(o,(0,0),o)
h=bg.copy();tit(h,'COMO JOGAR',84);d=ImageDraw.Draw(h);y=172
for a,b in [('Andar','W A S D'),('Mirar','mouse ou setas'),('Atirar','clique ou Ctrl'),('Abrir e usar','E, espaço ou botão direito'),('Trocar de arma','1 a 7 ou roda do mouse'),('Mapa','M ou Tab'),('Ver por fora','V'),('Pisar leve','segure Shift'),('Salvar rápido, voltar','F6, F9')]:
    d.text((800,y),a,(246,178,60),R(40),anchor='rm');d.text((850,y),b,(240,238,230),R(40),anchor='lm');y+=62
d.line((330,740,1382,740),(120,50,24),3)
d.text((856,790),'No celular, o polegar esquerdo anda e o direito mira.',(240,238,230),R(35),anchor='mm');d.text((856,842),'Barris explodem. Portas trancadas pedem chave da mesma cor.',(240,238,230),R(35),anchor='mm');lum(h,'HELP1')
c=bg.copy();L=Image.open('logo_jogo.png').convert('RGBA');L=L.crop(L.getbbox());L=L.resize((380,380*L.height//L.width),Image.LANCZOS);c.paste(L,(666,34),L);d=ImageDraw.Draw(c);y=360
U=Image.open('logo.png').resize((400,106),Image.LANCZOS);c.paste(U,(656,318),U);y=486
for a,b in [('Motor','DOOM, da id Software (GNU GPL v2)'),('Fases, arte, sons e música','projeto Freedoom (licença BSD)'),('Chip de música','Nuked OPL3, de Nuke.YKT'),('Imagens em alta','Real-ESRGAN'),('Port e versão em português','Useless Bytes Project')]:
    d.text((800,y),a,(246,178,60),R(35),anchor='rm');d.text((850,y),b,(240,238,230),R(35),anchor='lm');y+=62
d.text((856,840),'Jogo livre. O código-fonte acompanha o pacote do jogo.',(240,238,230),R(33),anchor='mm');d.text((856,888),'Sem ligação com a id Software nem com o projeto Freedoom.',(190,180,170),R(30),anchor='mm');lum(c,'CREDIT')
U_=Up('rrdb.onnx',2);e=U_(rgba(patch(W.get('ENDPIC'))[0],W.pal)[...,:3]);i=U_(rgba(patch(W.get('INTERPIC'))[0],W.pal)[...,:3]);Image.fromarray(i).save('hr/S_INTERPIC.webp','WEBP',quality=80,method=6)
Image.fromarray(e).save('/tmp/end.png');e[744:]=np.clip(cv2.GaussianBlur(e[700:744],(0,0),6)[np.linspace(43,0,56).astype(int)]*.7,0,255);e=Image.fromarray(e).resize((1280,960),Image.LANCZOS)
m=Image.new('L',e.size);ImageDraw.Draw(m).text((640,880),'FIM. POR ENQUANTO.',255,BO(64),anchor='mm');o=metal(m,Y,(28,10,6),6,(0,6),.05);e=e.convert('RGBA');e.alpha_composite(o);lum(e,'ENDPIC')
for n in ['END%d'%k for k in range(7)]:
    if W.get(n): save(do(U_,rgba(patch(W.get(n))[0],W.pal)),'hr/S_'+n+'.webp')
pickle.dump(NEW,open('new_lumps.pkl','wb'))
a=Image.new('RGB',(1712,1920));a.paste(h,(0,0));a.paste(c,(0,960));a.resize((1027,1152)).save('/tmp/te.png')
