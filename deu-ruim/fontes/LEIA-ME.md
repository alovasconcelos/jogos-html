# Deu Ruim: código-fonte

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
