# monta o HTML unico com o motor, o WAD e as imagens embutidos
import base64;T='/home/claude/tools/';B=lambda p:base64.b64encode(open(p,'rb').read()).decode()
s=open('/home/claude/port/web/index.src.html',encoding='utf8').read()
for k,p in(('FONTE',T+'russo.woff2'),('LOGO',T+'logo.png'),('JINGLE',T+'jingle.mp3'),('MOTOR','/home/claude/port/jogo.wasm'),('WAD',T+'deuruim.wad.gz'),('ALTA',T+'alta.bin')): s=s.replace('@'+k+'@',B(p))
open('/home/claude/port/deu-ruim.html','w',encoding='utf8').write(s);print(len(s)/1e6,'MB')
