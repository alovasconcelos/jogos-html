// DEU RUIM (Useless Bytes Project), derivado do codigo GPL do DOOM da id Software.
// Renderizador por software em alta resolucao e 32 bits de cor. Licenca: GNU GPL v2.
#ifndef __R_HI__
#define __R_HI__
#include <stdint.h>
#define MAXW 2560
#define MAXH 1200
typedef uint32_t px_t;
// quadro: RW x RH pixels; a interface 320x200 e ampliada RK vezes e centralizada em UX
extern int RW,RH,RK,UX;
extern px_t *fb;
extern px_t pal32[256];
extern float web_ifr; extern int interp_ok, ticid;
extern int web_palette, web_camera, web_smooth, web_pending;
typedef struct { short lw,lh,ox; unsigned char st,nm; int w[7],h[7]; px_t *m[7]; } himg_t;
himg_t *HR_Lump(int lump); himg_t *HR_Tex(int tex); himg_t *HR_Flat(int lump);
void HR_Init(void); void HR_LevelStart(void); void HR_FreeLevel(void);
void V_SetMode(int k,int w); void V_Clear(px_t c); void V_Tile(char*flat,int y0,int y1,int light);
void V_Dim(int x0,int y0,int x1,int y1,int l);
void V_Big(int x,int y,char*s); int V_BigW(char*s); void V_BigC(int y,char*s);
void V_Hires(int x,int y,himg_t*im,int flip,int light);
int D_Up(int c);
void V_LumpDraw(int x,int y,int lump);
#endif
