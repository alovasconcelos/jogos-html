import os,shutil,json,re,subprocess
P='pwa/deu-ruim/';T='/home/claude/tools/';s=open('deu-ruim.html',encoding='utf8').read()
s=s.replace('<!--PWA-->','''<link rel="manifest" href="manifest.json">
<link rel="icon" href="icones/icone-192.png">
<link rel="apple-touch-icon" href="icones/apple-touch-icon.png">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Deu Ruim">''')
s=s.replace('<!--SW-->','''<script>
addEventListener('load',()=>{try{navigator.serviceWorker.register('sw.js',{scope:'./'}).catch(()=>{})}catch(e){}});
{let pr=null;const b=$('ins');addEventListener('beforeinstallprompt',e=>{e.preventDefault();pr=e;b.hidden=false});b.onclick=async()=>{b.blur();if(!pr){aviso('Toque em Compartilhar e escolha "Adicionar à Tela de Início".',8);return}pr.prompt();await pr.userChoice.catch(()=>{});pr=null;b.hidden=true};addEventListener('appinstalled',()=>b.hidden=true);
if(/iP(hone|ad|od)/.test(navigator.userAgent)&&!navigator.standalone)b.hidden=false}
</script>''')
open(P+'index.html','w',encoding='utf8').write(s)
json.dump({'name':'Deu Ruim','short_name':'Deu Ruim','description':'Tiro em primeira pessoa com o motor aberto do Doom, em alta resolução e em português. Um jogo Useless Bytes Project.','lang':'pt-BR','start_url':'./','scope':'./','id':'./','display':'fullscreen','display_override':['fullscreen','standalone'],'orientation':'any','background_color':'#000000','theme_color':'#000000','categories':['games'],
 'icons':[{'src':'icones/icone-192.png','sizes':'192x192','type':'image/png'},{'src':'icones/icone-512.png','sizes':'512x512','type':'image/png'},{'src':'icones/icone-maskable-512.png','sizes':'512x512','type':'image/png','purpose':'maskable'}],
 'screenshots':[{'src':'icones/tela-celular.jpg','sizes':'720x1280','type':'image/jpeg','form_factor':'narrow'},{'src':'icones/tela-larga.jpg','sizes':'1280x720','type':'image/jpeg','form_factor':'wide'}]},open(P+'manifest.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
open(P+'sw.js','w').write('''const CACHE = 'deu-ruim-v1';
const ARQUIVOS = ['./', 'manifest.json', 'icones/icone-192.png', 'icones/icone-512.png', 'icones/apple-touch-icon.png'];
const url = p => new URL(p, self.registration.scope).href;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ARQUIVOS)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k.startsWith('deu-ruim-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  u.search = u.hash = '';
  const chave = u.href === url('index.html') ? url('./') : u.href;
  if (!ARQUIVOS.some(a => url(a) === chave)) return;
  const guardado = caches.open(CACHE).then(c => c.match(chave));
  const novo = fetch(chave, { cache: 'no-cache' }).then(async res => {
    if (res.ok && !res.redirected) await (await caches.open(CACHE)).put(chave, res.clone());
    return res;
  });
  e.waitUntil(novo.catch(() => {}));
  e.respondWith(guardado.then(g => g || novo));
});
''')
F='/home/claude/port/fontes_tmp/fontes/';shutil.rmtree('fontes_tmp',ignore_errors=True)
for d in('motor/src','motor/novos','pagina','arte','licencas'): os.makedirs(F+d)
for f in os.listdir('src'):
    if f.endswith(('.c','.h')): shutil.copy('src/'+f,F+'motor/src/'+f)
for f in os.listdir('new'): shutil.copy('new/'+f,F+'motor/novos/'+f)
shutil.copy('build.sh',F+'motor/');shutil.copy('port.py',F+'motor/');shutil.copy('web/index.src.html',F+'pagina/')
for f in('monta.py','pacote.py','icones.py'): shutil.copy(f,F+'pagina/')
for f in('wad.py','used.py','up.py','mkonnx.py','genspr.py','gentex.py','art.py','big.py','capa.py','telas.py','mkwad.py','logo_jogo.png'): shutil.copy(T+f,F+'arte/')
shutil.copy('/home/claude/src/doom-id/LICENSE.TXT',F+'licencas/GPL-2.0-motor.txt');shutil.copy(T+'Nuked-OPL3/LICENSE',F+'licencas/LGPL-2.1-Nuked-OPL3.txt')
fd=T+'fd/freedoom-0.13.0/'
for a in('COPYING.txt','CREDITS.txt','CREDITS-MUSIC.txt'): shutil.copy(fd+a,F+'licencas/Freedoom-'+a)
open(F+'LEIA-ME.md','w',encoding='utf8').write('''# Deu Ruim: código-fonte

Jogo do Useless Bytes Project feito a partir do código do DOOM que a id Software liberou
(https://github.com/id-Software/DOOM, licença GNU GPL v2). As mudanças também são GPL v2.
Quem distribuir o jogo precisa distribuir esta pasta junto, ou dizer onde baixá-la.

## O que tem aqui
- `motor/src`: o código C completo, pronto para compilar.
- `motor/build.sh`: compila com `pip install ziglang` e gera `motor/jogo.wasm`.
- `motor/port.py` e `motor/novos`: a receita que transforma o código original neste.
- `pagina/index.src.html`: a página do jogo (vídeo, som, teclado, mouse, toque, controle).
- `arte`: os scripts que ampliaram as imagens, montaram o WAD e desenharam capa, letras e telas.
  Os caminhos das pastas estão no começo de cada script e precisam ser ajustados.
- `licencas`: GPL v2 (motor), LGPL 2.1 (Nuked OPL3) e BSD (Freedoom).

## De onde vem cada parte
- Motor: DOOM, id Software, GPL v2. O renderizador (`r_hi.c`) e a ponte com o navegador (`web.c`) são novos.
- Fases, sprites, texturas, músicas e sons: Freedoom 0.13.0 (https://freedoom.github.io), licença BSD.
- Emulador do chip de som: Nuked OPL3, de Nuke.YKT, LGPL 2.1 ou posterior.
- Ampliação das imagens: Real-ESRGAN (https://github.com/xinntao/Real-ESRGAN), BSD.
- Letras: Black Ops One e Russo One, SIL Open Font License.

DOOM é marca da id Software. Este jogo não tem ligação com ela nem com o projeto Freedoom.
''')
shutil.rmtree(P+'fontes',ignore_errors=True);shutil.copytree(F,P+'fontes')
if os.path.exists('deu-ruim.zip'): os.remove('deu-ruim.zip')
subprocess.run('cd pwa && zip -q -r -9 ../deu-ruim.zip deu-ruim',shell=True,check=True);print(os.path.getsize('deu-ruim.zip')/1e6)
