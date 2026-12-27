// DEU RUIM (Useless Bytes Project), derivado do codigo GPL do DOOM da id Software.
// Renderizador por software em alta resolucao e 32 bits de cor. Licenca: GNU GPL v2.
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <math.h>
#include "doomdef.h"
#include "doomstat.h"
#include "r_local.h"
#include "r_sky.h"
#include "p_local.h"
#include "w_wad.h"
#include "z_zone.h"
#include "v_video.h"
#include "r_hi.h"
#include "web.h"
#include "m_bbox.h"
#include "m_random.h"
typedef struct{int originx,originy,patch;}texpatch_t;typedef struct{char name[8];short width,height,patchcount;texpatch_t patches[1];}texture_t; // igual a r_data.c
extern texture_t**textures;extern int numtextures,firstflat,lastflat,numflats,firstspritelump,lastspritelump;

int RW=1280,RH=800,RK=4,UX=0; px_t *fb; px_t pal32[256]; static px_t *fbA,*fbB;
float web_ifr=1; int interp_ok,ticid=1,web_palette,web_camera,web_smooth=1,web_pending;

/* ---------- imagens com mipmaps, guardadas por coluna ---------- */
static himg_t *hl,*ht; static unsigned char *hkeep;
static void hfree(himg_t*h){for(int i=0;i<h->nm;i++)free(h->m[i]);h->nm=0;h->st=0;}
static void mips(himg_t*h,px_t*b,int w,int hh){
  for(int i=0;i<h->nm;i++)free(h->m[i]);
  h->nm=1;h->m[0]=b;h->w[0]=w;h->h[0]=hh;
  while(h->nm<7&&w>=8&&hh>=8){int W=w/2,H=hh/2;px_t*s=h->m[h->nm-1],*d=malloc(W*H*4);
    for(int x=0;x<W;x++)for(int y=0;y<H;y++){px_t p[4]={s[2*x*hh+2*y],s[2*x*hh+2*y+1],s[(2*x+1)*hh+2*y],s[(2*x+1)*hh+2*y+1]};
      unsigned r=0,g=0,bb=0,a=0;for(int i=0;i<4;i++){unsigned q=p[i]>>24;r+=(p[i]&255)*q;g+=(p[i]>>8&255)*q;bb+=(p[i]>>16&255)*q;a+=q;}
      d[x*H+y]=a?(r/a)|(g/a)<<8|(bb/a)<<16|((a+2)/4)<<24:0;}
    h->m[h->nm]=d;h->w[h->nm]=W;h->h[h->nm]=H;h->nm++;w=W;hh=H;}
}
static void frompatch(himg_t*h,patch_t*p){int w=p->width,H=p->height;px_t*b=calloc(w*H+1,4);
  for(int x=0;x<w;x++){column_t*c=(column_t*)((byte*)p+p->columnofs[x]);
    while(c->topdelta!=0xff){byte*s=(byte*)c+3;for(int i=0;i<c->length;i++)if(c->topdelta+i<H)b[x*H+c->topdelta+i]=pal32[s[i]];c=(column_t*)((byte*)c+c->length+4);}}
  h->lw=w;h->lh=H;h->ox=0;mips(h,b,w,H);}
himg_t *HR_Lump(int l){himg_t*h=&hl[l];if(!h->st){frompatch(h,W_CacheLumpNum(l,PU_CACHE));h->st=1;h->st+=host_want(0,l,lumpinfo[l].name);}return h;}
himg_t *HR_Flat(int l){himg_t*h=&hl[l];if(!h->st){byte*s=W_CacheLumpNum(l,PU_CACHE);px_t*b=malloc(4096*4);
  // flats ficam por linha: aqui "coluna" e uma linha do chao
  for(int i=0;i<4096;i++)b[i]=pal32[s[i]];h->lw=h->lh=64;mips(h,b,64,64);h->st=1;h->st+=host_want(2,l,lumpinfo[l].name);}return h;}
himg_t *HR_Tex(int t){himg_t*h=&ht[t];if(!h->st){texture_t*x=textures[t];int W=x->width,H=x->height;px_t*b=calloc(W*H,4);
  for(int i=0;i<x->patchcount;i++){patch_t*p=W_CacheLumpNum(x->patches[i].patch,PU_CACHE);
    for(int c=0;c<p->width;c++){int X=x->patches[i].originx+c;if(X<0||X>=W)continue;column_t*q=(column_t*)((byte*)p+p->columnofs[c]);
      while(q->topdelta!=0xff){byte*s=(byte*)q+3;for(int k=0;k<q->length;k++){int Y=x->patches[i].originy+q->topdelta+k;if(Y>=0&&Y<H)b[X*H+Y]=pal32[s[k]];}q=(column_t*)((byte*)q+q->length+4);}}}
  h->lw=W;h->lh=H;mips(h,b,W,H);h->st=1;h->st+=host_want(1,t,x->name);}return h;}
static byte*hbuf;static int hcap;
EXPORT("hr_buf") byte*hr_buf(int n){if(n>hcap){free(hbuf);hbuf=malloc(n);hcap=n;}return hbuf;}
// chega uma imagem em alta (RGBA por linha) vinda do navegador
EXPORT("hr_put") void hr_put(int kind,int id,int w,int H,int half){himg_t*h=kind==1?&ht[id]:&hl[id];if(h->st!=2)return;h->st=3;
  px_t*s=(px_t*)hbuf,*b;
  if(half&&w>=64&&H>=64){int W=w/2,G=H/2;for(int y=0;y<G;y++)for(int x=0;x<W;x++){px_t p[4]={s[2*y*w+2*x],s[2*y*w+2*x+1],s[(2*y+1)*w+2*x],s[(2*y+1)*w+2*x+1]};unsigned c[4]={0};
      for(int i=0;i<4;i++)for(int k=0;k<4;k++)c[k]+=p[i]>>(8*k)&255;s[y*W+x]=c[0]/4|c[1]/4<<8|c[2]/4<<16|c[3]/4<<24;}w=W;H=G;}
  b=malloc(w*H*4);
  if(kind==2)memcpy(b,s,w*H*4);else for(int y=0;y<H;y++)for(int x=0;x<w;x++)b[x*H+y]=s[y*w+x];
  if(kind==0&&h->lh==200){int lw=(int)(200.0*w/H+.5);if(lw>h->lw+8){h->ox=(h->lw-lw)/2;h->lw=lw;}}
  mips(h,b,w,H);}
void HR_Init(void){hl=calloc(numlumps,sizeof*hl);ht=calloc(numtextures+1,sizeof*ht);hkeep=calloc(numlumps,1);
  static char*k[]={"PLAY","PUNG","PISG","PISF","SHTG","SHTF","CHGG","CHGF","MISG","MISF","SAWG","PLSG","PLSF","BFGG","BFGF","PUFF","BLUD","MISL","CLIP","SHOT",0};
  for(int l=firstspritelump;l<=lastspritelump;l++)for(int i=0;k[i];i++)if(!strncasecmp(lumpinfo[l].name,k[i],4))hkeep[l]=1;}
void HR_FreeLevel(void){for(int i=0;i<numtextures;i++)if(ht[i].st>1)hfree(&ht[i]);
  for(int i=firstflat;i<=lastflat;i++)if(hl[i].st)hfree(&hl[i]);
  for(int i=firstspritelump;i<=lastspritelump;i++)if(hl[i].st&&!hkeep[i])hfree(&hl[i]);}
static void wantspr(int s){for(int j=0;j<sprites[s].numframes;j++)for(int k=0;k<8;k++)HR_Lump(firstspritelump+sprites[s].spriteframes[j].lump[k]);}
void HR_LevelStart(void){byte*tp=calloc(numtextures+numflats,1),*fp=tp+numtextures;
  for(int i=0;i<numsides;i++)tp[sides[i].toptexture]=tp[sides[i].midtexture]=tp[sides[i].bottomtexture]=1;
  tp[skytexture]=1;for(int i=0;i<numsectors;i++)fp[sectors[i].floorpic]=fp[sectors[i].ceilingpic]=1;
  P_AnimPrecache(tp,fp);
  for(int i=1;i<numtextures;i++)if(tp[i])HR_Tex(i);for(int i=0;i<numflats;i++)if(fp[i]&&i!=skyflatnum)HR_Flat(firstflat+i);free(tp);
  for(int l=firstspritelump;l<=lastspritelump;l++)if(hkeep[l])HR_Lump(l);
  byte sp[512]={0};for(thinker_t*t=thinkercap.next;t!=&thinkercap;t=t->next)if(t->function.acp1==(actionf_p1)P_MobjThinker){mobj_t*m=(mobj_t*)t;sp[m->sprite]=1;
    switch(m->type){case MT_TROOP:sp[SPR_BAL1]=1;break;case MT_HEAD:sp[SPR_BAL2]=1;break;case MT_BRUISER:sp[SPR_BAL7]=1;break;case MT_BARREL:sp[SPR_BEXP]=1;break;case MT_TELEPORTMAN:sp[SPR_TFOG]=1;default:;}}
  for(int i=0;i<numsprites&&i<512;i++)if(sp[i])wantspr(i);}

/* ---------- video ---------- */
void V_Init(void){byte*p=W_CacheLumpName("PLAYPAL",PU_STATIC);for(int i=0;i<256;i++)pal32[i]=p[i*3]|p[i*3+1]<<8|p[i*3+2]<<16|0xff000000u;
  fbA=malloc(MAXW*MAXH*4);fbB=malloc(MAXW*MAXH*4);fb=malloc(MAXW*MAXH*4);memset(fb,0,MAXW*MAXH*4);}
void V_SetMode(int k,int w){if(k<1)k=1;if(k>6)k=6;if(w>MAXW)w=MAXW;if(w<320*k)w=320*k;w&=~3;if(k==RK&&w==RW)return;RK=k;RH=200*k;RW=w;UX=(w-320*k)/2;R_SetViewSize(screenblocks,0);web_newmode=1;V_Clear(0);}
#define LIT(p,l) ((((p)&0xff00ff)*(l)>>8&0xff00ff)|(((p)&0xff00)*(l)>>8&0xff00)|0xff000000u)
static inline px_t mix(px_t d,px_t s,unsigned a){unsigned i=256-a;return(((d&0xff00ff)*i+(s&0xff00ff)*a)>>8&0xff00ff)|(((d&0xff00)*i+(s&0xff00)*a)>>8&0xff00)|0xff000000u;}
void V_Clear(px_t c){c|=0xff000000u;for(int i=0,n=RW*RH;i<n;i++)fb[i]=c;}
void V_Dim(int x0,int y0,int x1,int y1,int l){for(int y=y0;y<y1;y++){px_t*d=fb+y*RW;for(int x=x0;x<x1;x++)d[x]=LIT(d[x],l);}}
void V_Tile(char*name,int y0,int y1,int l){himg_t*f=HR_Flat(W_GetNumForName(name));int n=f->w[0];
  for(int y=y0;y<y1;y++){px_t*s=f->m[0]+((y*n/(64*RK))%n)*n,*d=fb+y*RW;for(int x=0;x<RW;x++){px_t p=s[(x*n/(64*RK))%n];d[x]=LIT(p,l);}}}
// desenha uma figura da interface, com filtro bilinear
void V_Hires(int X,int Y,himg_t*im,int flip,int light){
  X+=im->ox;int x0=UX+X*RK,y0=Y*RK,x1=x0+im->lw*RK,y1=y0+im->lh*RK,m=0;
  while(m<im->nm-1&&im->h[m+1]>=im->lh*RK*.9f)m++;
  int w=im->w[m],h=im->h[m];px_t*s=im->m[m];float su=(float)w/(im->lw*RK),sv=(float)h/(im->lh*RK);
  int cx0=x0<0?0:x0,cx1=x1>RW?RW:x1,cy0=y0<0?0:y0,cy1=y1>RH?RH:y1;int near_=fabsf(su-1)<.01f&&fabsf(sv-1)<.01f;
  for(int x=cx0;x<cx1;x++){float u=(x-x0+.5f)*su-.5f;if(flip)u=w-1-u;int iu=(int)floorf(u),fu=(int)((u-iu)*256);int u1=iu+1;if(iu<0)iu=0;if(iu>=w)iu=w-1;if(u1<0)u1=0;if(u1>=w)u1=w-1;
    px_t*a=s+iu*h,*b=s+u1*h,*d=fb+cy0*RW+x;
    if(near_){a=s+(fu>127?u1:iu)*h;for(int y=cy0;y<cy1;y++,d+=RW){px_t p=a[y-y0];unsigned q=p>>24;if(!q)continue;if(light!=256)p=LIT(p,light);*d=q>250?p|0xff000000u:mix(*d,p,q+1);}continue;}
    for(int y=cy0;y<cy1;y++,d+=RW){float v=(y-y0+.5f)*sv-.5f;int iv=(int)floorf(v),fv=(int)((v-iv)*256),v1=iv+1;if(iv<0)iv=0;if(v1>=h)v1=h-1;if(iv>=h)iv=h-1;
      px_t p[4]={a[iv],b[iv],a[v1],b[v1]};unsigned k[4]={(256-fu)*(256-fv)>>8,fu*(256-fv)>>8,(256-fu)*fv>>8,fu*fv>>8},A=0,r=0,g=0,l=0;
      for(int i=0;i<4;i++){unsigned q=(p[i]>>24)*k[i];A+=q;r+=(p[i]&255)*q;g+=(p[i]>>8&255)*q;l+=(p[i]>>16&255)*q;}
      if(A<256)continue;px_t c=(r/A)|(g/A)<<8|(l/A)<<16;if(light!=256)c=LIT(c,light);unsigned q=A>>8;*d=q>248?c|0xff000000u:mix(*d,c,q+1);}}}
void V_LumpDraw(int x,int y,int l){patch_t*p=W_CacheLumpNum(l,PU_CACHE);y-=p->topoffset;x-=p->leftoffset;
  if(p->width==320&&p->height==200)V_Clear(0);V_Hires(x,y,HR_Lump(l),0,256);}
void V_DrawPatch(int x,int y,int scrn,patch_t*p){V_LumpDraw(x,y,W_LumpOf(p));}
void V_DrawPatchDirect(int x,int y,int scrn,patch_t*p){V_LumpDraw(x,y,W_LumpOf(p));}
void V_DrawPatchFlipped(int x,int y,int scrn,patch_t*p){V_Hires(x-p->leftoffset,y-p->topoffset,HR_Lump(W_LumpOf(p)),1,256);}
int D_Up(int c){c&=255;if(c>='a'&&c<='z')return c-32;if(c>=0xe0&&c<=0xfe&&c!=0xf7)return c-32;return c;}
static int bg[256],bginit;
static int bigl(int c){if(!bginit){bginit=1;for(int i=0;i<256;i++){char n[9];sprintf(n,"BIG%03d",i);bg[i]=W_CheckNumForName(n);}}return bg[D_Up(c)];}
int V_BigW(char*s){int w=0;for(;*s;s++){int l=bigl(*s);w+=l<0?6:((patch_t*)W_CacheLumpNum(l,PU_CACHE))->width;}return w;}
void V_Big(int x,int y,char*s){for(;*s;s++){int l=bigl(*s);if(l<0){x+=6;continue;}V_LumpDraw(x,y,l);x+=((patch_t*)W_CacheLumpNum(l,PU_CACHE))->width;}}
void V_BigC(int y,char*s){V_Big(160-V_BigW(s)/2,y,s);}

/* ---------- transicao entre telas ---------- */
static int wy[MAXW];static int wn;
void wipe_Grab(int end){memcpy(end?fbB:fbA,fb,RW*RH*4);}
void wipe_Begin(void){wn=RW/(2*RK)+1;wy[0]=-(M_Random()%16);for(int i=1;i<wn;i++){wy[i]=wy[i-1]+(M_Random()%3)-1;if(wy[i]>0)wy[i]=0;if(wy[i]==-16)wy[i]=-15;}}
int wipe_Step(int tics){int done=1;while(tics--){done=1;for(int i=0;i<wn;i++){if(wy[i]<0){wy[i]++;done=0;}else if(wy[i]<200){wy[i]+=wy[i]<16?wy[i]+1:8;if(wy[i]>200)wy[i]=200;done=0;}}}
  for(int y=0;y<RH;y++){px_t*d=fb+y*RW,*b=fbB+y*RW;for(int i=0;i<wn;i++){int o=wy[i]<0?0:wy[i]*RK,x0=i*2*RK,x1=x0+2*RK;if(x1>RW)x1=RW;if(x0>=x1)break;memcpy(d+x0,y<o?b+x0:fbA+(y-o)*RW+x0,(x1-x0)*4);}}
  return done;}

/* ---------- vista ---------- */
fixed_t viewx,viewy,viewz,viewcos,viewsin;angle_t viewangle;player_t*viewplayer;int viewangleoffset,validcount=1,extralight,sscount,framecount;
int viewwidth,viewheight,scaledviewwidth,viewwindowx,viewwindowy,centery;
static double vx,vy,vz,vcos,vsin,focal,cx,cy;
static int fixedlight,fixedinv;
boolean setsizeneeded;int setblocks;
void R_SetViewSize(int b,int d){setsizeneeded=true;setblocks=b;}
void R_ExecuteSetViewSize(void){setsizeneeded=false;viewwidth=scaledviewwidth=RW;viewheight=(setblocks>=11?200:168)*RK;viewwindowx=viewwindowy=0;cx=RW*.5;cy=viewheight*.5;centery=viewheight/2;focal=160.0*RK;}
static inline int lightof(float ll,float s,int cap){if(fixedlight)return fixedlight;float j=s*16;if(cap&&j>47)j=47;float v=(15-ll)*4-j*.5f;if(v<0)v=0;if(v>31)v=31;static int tb[256],ok;if(!ok){ok=1;for(int i=0;i<256;i++)tb[i]=(int)(256*powf(1-i/256.f,.8f)+.5f);}return tb[(int)(v*8)];}
static inline float baselight(int l){float f=l/16.f+extralight;return f>15?15:f<0?0:f;}

short flc[MAXW],clc[MAXW];static short negone[MAXW],vh[MAXW];
#define MAXOPEN (MAXW*400)
static short openings[MAXOPEN],*lastop;
#define MAXPLANES 2048
typedef struct{fixed_t height;int picnum,lightlevel,minx,maxx;unsigned short pad0,top[MAXW],pad1,pad2,bottom[MAXW],pad3;}vp_t;
static vp_t*planes,*lastplane;static vp_t*fplane,*cplane;
#define MAXDS 8192
typedef struct{seg_t*line;int x1,x2;float s1,s2;double iz0,izs,uz0,uzs;int sil;fixed_t bsil,tsil;short*top,*bot,*mask;}ds_t;
static ds_t dsegs[MAXDS],*dsp;

/* ---------- colunas e faixas ---------- */
// filtro bilinear com os quatro canais em um inteiro de 64 bits
typedef uint64_t q_t;
#define QM 0x00ff00ff00ff00ffULL
static inline q_t ex(px_t p){return(p&0xff00ffu)|((q_t)(p&0xff00ff00u)<<24);}
static inline px_t pk(q_t x){return(px_t)(x&0xff00ff)|(px_t)(x>>24&0xff00ff00u);}
static inline q_t ql(q_t a,q_t b,unsigned f){return((a*(256-f)+b*f)>>8)&QM;}
static inline q_t prem(px_t p,int l){unsigned a=p>>24;if(a>250)return((ex(p)*l>>8)&0x000000ff00ff00ffULL)|(255ULL<<48);if(a<3)return 0;unsigned m=(a+1)*l>>8;return((ex(p)*m>>8)&0x000000ff00ff00ffULL)|(q_t)a<<48;}
static inline int mipof(himg_t*im,float*tpp){int m=0;while(*tpp>1.45f&&m<im->nm-1){*tpp*=.5f;m++;}return m;}
// parede: coluna x, linhas yl..yh. u em unidades do mapa; mid = altura do topo da textura
static void wallcol(himg_t*im,int x,int yl,int yh,double u,float du,double mid,double sc,int l){
  if(yl<0)yl=0;if(yh>=viewheight)yh=viewheight-1;if(yl>yh)return;
  float S=(float)im->h[0]/im->lh,tpp=S/sc,t2=S*du*.6f;if(t2>tpp)tpp=t2;int m=mipof(im,&tpp);
  int w=im->w[m],h=im->h[m];double su=(double)w/im->lw,sv=(double)h/im->lh;
  u-=floor(u/im->lw)*im->lw;double U=u*su,v=mid+(yl+.5-cy)/sc;v-=floor(v/im->lh)*im->lh;v*=sv;
  int H=h<<16,dv=(int)(sv/sc*65536);if(dv>=H)dv%=H;px_t*d=fb+yl*RW+x,*src=im->m[m];int n=yh-yl+1;
  if(web_smooth&&tpp<.95f){double uf=U-.5+w;int c0=(int)uf;unsigned fu=(unsigned)((uf-c0)*256);c0%=w;int c1=c0+1==w?0:c0+1;px_t*s0=src+c0*h,*s1=src+c1*h;int V=(int)((v-.5)*65536),cur=-1;if(V<0)V+=H;if(V>=H)V-=H;q_t A=0,B=0;
    for(;n--;d+=RW){int i=V>>16;if(i!=cur){int k=i+1==h?0:i+1;A=ql(ex(s0[i]),ex(s1[i]),fu)*l>>8&QM;B=ql(ex(s0[k]),ex(s1[k]),fu)*l>>8&QM;cur=i;}*d=pk(ql(A,B,V>>8&255))|0xff000000u;V+=dv;if(V>=H)V-=H;}
    return;}
  px_t*s=src+((int)U%w)*h;int V=(int)(v*65536);if(V>=H)V-=H;
  for(;n--;d+=RW){px_t p=s[V>>16];*d=LIT(p,l);V+=dv;if(V>=H)V-=H;}}
// coluna com transparencia (sprites, grades). mode: 0 normal, 1 sombra (camuflado), 2 brilho aditivo
static int fuzzp;
static void maskcol(himg_t*im,int x,int yl,int yh,double U0,float tpp,int m,double top,double sc,int l,int mode){
  int h=im->h[m],w=im->w[m];double sv=(double)h/im->lh,dvf=sv/sc;
  int a=(int)ceil(top-.5),b=(int)ceil(top+im->lh*sc-.5)-1;if(a>yl)yl=a;if(b<yh)yh=b;if(yl>yh)return;
  px_t*src=im->m[m];int dv=(int)(dvf*65536),M=(h<<16)-1;double v0=(yl+.5-top)*dvf;
  if(web_smooth&&tpp<.95f&&mode!=1){double uf=U0-.5;int c0=(int)floor(uf);unsigned fu=(unsigned)((uf-c0)*256);int c1=c0+1;if(c0<0)c0=0;if(c1<0)c1=0;if(c0>=w)c0=w-1;if(c1>=w)c1=w-1;px_t*s0=src+c0*h,*s1=src+c1*h,*d=fb+yl*RW+x;
    int V=(int)((v0-.5)*65536),cur=-99999;q_t A=0,B=0;for(int y=yl;y<=yh;y++,d+=RW,V+=dv){int i=V>>16;if(i!=cur){int a=i<0?0:i>=h?h-1:i,b=i+1<0?0:i+1>=h?h-1:i+1;A=ql(prem(s0[a],l),prem(s1[a],l),fu);B=ql(prem(s0[b],l),prem(s1[b],l),fu);cur=i;}
      q_t q=ql(A,B,V>>8&255);unsigned a=q>>48&255;if(a<6)continue;if(mode==2){px_t z=*d,p=pk(q);unsigned r=(z&255),g=z>>8&255,bb=z>>16&255,pr=p&255,pg=p>>8&255,pb=p>>16&255;r+=pr-r*pr/320;g+=pg-g*pg/320;bb+=pb-bb*pb/320;*d=(r>255?255:r)|(g>255?255:g)<<8|(bb>255?255:bb)<<16|0xff000000u;continue;}
      *d=a>249?pk(q)|0xff000000u:pk(q+(ex(*d)*(256-a)>>8&QM))|0xff000000u;}
    return;}
  int smooth=0;static const float ou[4]={0},ov[4]={0};
  for(int k=0;k<(smooth?2:1);k++){int st=smooth?2:1,o=(x&1)|(((yl+k)&1)<<1);int c=(int)floor(U0+(smooth?ou[o]:0));if(c<0)c=0;if(c>=w)c=w-1;px_t*s=src+c*h;
    int V=(int)((v0+(smooth?ov[o]:0))*65536)+dv*k,D=dv*st;px_t*d=fb+(yl+k)*RW+x;
    for(int y=yl+k;y<=yh;y+=st,d+=st*RW,V+=D){int q=V<0?0:V>M?M:V;px_t p=s[q>>16];unsigned A=p>>24;if(A<8)continue;
      if(mode==1){static const signed char fz[32]={1,-1,1,-1,1,1,-1,1,1,-1,1,1,1,-1,1,1,1,-1,-1,-1,-1,1,-1,-1,1,1,1,1,-1,1,-1,1};
        int o2=fz[(fuzzp+(y/RK)*7+(x/RK)*13)&31]*RK*2,yy=y+o2;if(yy<0)yy=0;if(yy>=viewheight)yy=viewheight-1;px_t z=fb[yy*RW+x];*d=mix(*d,LIT(z,176),A+1);continue;}
      p=LIT(p,l);
      if(mode==2){px_t z=*d;unsigned r=(z&255),g=z>>8&255,bb=z>>16&255,pr=(p&255)*A/255,pg=(p>>8&255)*A/255,pb=(p>>16&255)*A/255;r+=pr-r*pr/320;g+=pg-g*pg/320;bb+=pb-bb*pb/320;*d=(r>255?255:r)|(g>255?255:g)<<8|(bb>255?255:bb)<<16|0xff000000u;continue;}
      *d=A>247?p:mix(*d,p,A+1);}}}

/* ---------- planos (chao, teto e ceu) ---------- */
static int spanstart[MAXH];
static himg_t*pimg;static double pheight;static float plight;
static void mapplane(int y,int x1,int x2){
  double z=pheight*focal/fabs(y+.5-cy);int l=lightof(plight,(float)(focal/z/RK),0);
  float S=pimg->w[0]/64.f,tpp=S*z/focal,r=(float)(z/pheight);if(r>1)tpp*=sqrtf(r);int m=mipof(pimg,&tpp),n=pimg->w[m],b=0;while((1<<b)<n)b++;int sh=32-b;px_t*s=pimg->m[m];
  double k=z/focal,ox=(x1+.5-cx)*k,wx=vx+vcos*z+vsin*ox,wy=-(vy+vsin*z-vcos*ox),dx=vsin*k,dy=vcos*k,F=67108864.0; // 2^32/64
  uint32_t u=(uint32_t)(int64_t)(wx*F),v=(uint32_t)(int64_t)(wy*F),du=(uint32_t)(int64_t)(dx*F),dv=(uint32_t)(int64_t)(dy*F);px_t*d=fb+y*RW+x1;int c=x2-x1+1;
  if(web_smooth&&tpp<.95f){uint32_t hf=1u<<(sh-1);u-=hf;v-=hf;int fs=sh-8,mk=n-1;
    for(;c--;d++){unsigned x0=u>>sh,y0=v>>sh,x1=(x0+1)&mk,y1=(y0+1)&mk,fu=u>>fs&255,fv=v>>fs&255;px_t*a=s+y0*n,*b=s+y1*n;q_t p=ql(ql(ex(a[x0]),ex(a[x1]),fu),ql(ex(b[x0]),ex(b[x1]),fu),fv);*d=pk(p*l>>8&QM)|0xff000000u;u+=du;v+=dv;}return;}
  for(;c--;d++){px_t p=s[(v>>sh)*n+(u>>sh)];*d=LIT(p,l);u+=du;v+=dv;}}
static vp_t*findplane(fixed_t h,int pic,int light){if(pic==skyflatnum){h=0;light=0;}vp_t*c;for(c=planes;c<lastplane;c++)if(c->height==h&&c->picnum==pic&&c->lightlevel==light)return c;
  if(lastplane-planes>=MAXPLANES)return planes;lastplane++;c->height=h;c->picnum=pic;c->lightlevel=light;c->minx=RW;c->maxx=-1;memset(c->top,0xff,RW*2);return c;}
static vp_t*checkplane(vp_t*p,int a,int b){int il,ih,ul,uh,x;if(a<p->minx){il=p->minx;ul=a;}else{ul=p->minx;il=a;}if(b>p->maxx){ih=p->maxx;uh=b;}else{uh=p->maxx;ih=b;}
  for(x=il;x<=ih;x++)if(p->top[x]!=0xffff)break;if(x>ih){p->minx=ul;p->maxx=uh;return p;}
  if(lastplane-planes>=MAXPLANES)return p;vp_t*n=lastplane++;n->height=p->height;n->picnum=p->picnum;n->lightlevel=p->lightlevel;n->minx=a;n->maxx=b;memset(n->top,0xff,RW*2);return n;}
static void drawsky(vp_t*p){himg_t*im=HR_Tex(texturetranslation[skytexture]);int s=fixedlight;double iv=1.0/RK;
  for(int x=p->minx;x<=p->maxx;x++){int a=p->top[x],b=p->bottom[x];if(a==0xffff||a>b)continue;double an=viewangle/4294967296.0*1024-atan((x+.5-cx)/focal)/(2*M_PI)*1024;
    wallcol(im,x,a,b,an,(float)iv,100,1/iv,256);}fixedlight=s;}
static void drawplanes(void){for(vp_t*p=planes;p<lastplane;p++){if(p->minx>p->maxx)continue;if(p->picnum==skyflatnum){drawsky(p);continue;}
  pimg=HR_Flat(firstflat+flattranslation[p->picnum]);pheight=fabs(p->height/65536.0-vz);plight=baselight(p->lightlevel);
  p->top[p->maxx+1]=0xffff;*(&p->top[p->minx]-1)=0xffff;
  for(int x=p->minx;x<=p->maxx+1;x++){int t1=p->top[x-1],b1=p->bottom[x-1],t2=p->top[x],b2=p->bottom[x];
    while(t1<t2&&t1<=b1){mapplane(t1,spanstart[t1],x-1);t1++;}while(b1>b2&&b1>=t1){mapplane(b1,spanstart[b1],x-1);b1--;}
    while(t2<t1&&t2<=b2)spanstart[t2++]=x;while(b2>b1&&b2>=t2)spanstart[b2--]=x;}}}
visplane_t*R_FindPlane(fixed_t h,int p,int l){return(visplane_t*)findplane(h,p,l);}

/* ---------- paredes ---------- */
seg_t*curline;side_t*sidedef;line_t*linedef;sector_t*frontsector,*backsector;visplane_t*floorplane,*ceilingplane;
static double S_iz0,S_izs,S_uz0,S_uzs; // 1/z e u/z no centro da coluna 0, e o passo por coluna
static inline void toview(fixed_t x,fixed_t y,double*tx,double*tz){double dx=x/65536.0-vx,dy=y/65536.0-vy;*tz=dx*vcos+dy*vsin;*tx=dx*vsin-dy*vcos;}
void R_ClipPassWallSegment(int,int);void R_ClipSolidWallSegment(int,int);
void R_AddLine(seg_t*line){double x1,z1,x2,z2;curline=line;toview(line->v1->x,line->v1->y,&x1,&z1);toview(line->v2->x,line->v2->y,&x2,&z2);
  if(x1*z2-x2*z1>=0)return;const double N=.5;if(z1<N&&z2<N)return;double hw=RW*.5/focal;
  if((x1>z1*hw&&x2>z2*hw)||(x1<-z1*hw&&x2<-z2*hw))return;
  double len=hypot(x2-x1,z2-z1),u1=(line->offset+(double)line->sidedef->textureoffset)/65536.0,u2=u1+len;
  if(z1<N){double t=(N-z1)/(z2-z1);x1+=(x2-x1)*t;u1+=(u2-u1)*t;z1=N;}else if(z2<N){double t=(N-z1)/(z2-z1);x2=x1+(x2-x1)*t;u2=u1+(u2-u1)*t;z2=N;}
  double a=cx+x1/z1*focal,b=cx+x2/z2*focal;if(b<=0||a>=RW)return;int p=a<0?0:(int)ceil(a-.5),q=b>RW?RW-1:(int)ceil(b-.5)-1;if(p>q)return;
  double d=b-a;if(d<1e-6)d=1e-6;S_izs=(1/z2-1/z1)/d;S_iz0=1/z1+(.5-a)*S_izs;S_uzs=(u2/z2-u1/z1)/d;S_uz0=u1/z1+(.5-a)*S_uzs;
  backsector=line->backsector;
  if(!backsector||backsector->ceilingheight<=frontsector->floorheight||backsector->floorheight>=frontsector->ceilingheight){R_ClipSolidWallSegment(p,q);return;}
  if(backsector->ceilingheight==frontsector->ceilingheight&&backsector->floorheight==frontsector->floorheight&&backsector->ceilingpic==frontsector->ceilingpic&&backsector->floorpic==frontsector->floorpic&&backsector->lightlevel==frontsector->lightlevel&&!line->sidedef->midtexture)return;
  R_ClipPassWallSegment(p,q);}
typedef struct{int first,last;}cliprange_t;extern cliprange_t solidsegs[];
boolean R_CheckBBox(fixed_t*b){if(viewx>=b[BOXLEFT]&&viewx<=b[BOXRIGHT]&&viewy>=b[BOXBOTTOM]&&viewy<=b[BOXTOP])return true;
  double hw=RW*.5/focal,mn=1e9,mx=-1e9;int beh=0,L=0,R=0;for(int i=0;i<4;i++){double x,z;toview(b[i&1?BOXRIGHT:BOXLEFT],b[i&2?BOXTOP:BOXBOTTOM],&x,&z);if(x>z*hw)R++;if(x<-z*hw)L++;if(z<.5){beh++;continue;}double s=cx+x/z*focal;if(s<mn)mn=s;if(s>mx)mx=s;}
  if(beh==4||L==4||R==4)return false;if(beh)return true;int a=mn<0?0:(int)mn,c=mx>=RW?RW-1:(int)mx;if(a>c)return false;cliprange_t*s=solidsegs;while(s->last<c)s++;return !(a>=s->first&&c<=s->last);}
static inline int icl(double v){return v<-30000?-30000:v>30000?30000:(int)ceil(v-.5);} // primeira linha com centro >= v
static float walllight(void){int l=frontsector->lightlevel;if(curline->v1->y==curline->v2->y)l-=16;else if(curline->v1->x==curline->v2->x)l+=16;return baselight(l);}
void R_StoreWallRange(int start,int stop){if(dsp==&dsegs[MAXDS]||start>stop)return;sidedef=curline->sidedef;linedef=curline->linedef;linedef->flags|=ML_MAPPED;
  ds_t*ds=dsp;ds->x1=start;ds->x2=stop;ds->line=curline;ds->iz0=S_iz0;ds->izs=S_izs;ds->uz0=S_uz0;ds->uzs=S_uzs;ds->s1=focal*(S_iz0+start*S_izs);ds->s2=focal*(S_iz0+stop*S_izs);
  double wt=frontsector->ceilingheight/65536.0-vz,wb=frontsector->floorheight/65536.0-vz,wh=0,wl=0,mm=0,tm=0,bm=0,ro=sidedef->rowoffset/65536.0;
  int mid=0,tt=0,bt=0,mf,mc,masked=0;ds->mask=0;
  if(!backsector){mid=texturetranslation[sidedef->midtexture];mf=mc=1;mm=linedef->flags&ML_DONTPEGBOTTOM?wb+textureheight[sidedef->midtexture]/65536.0:wt;mm+=ro;
    ds->sil=SIL_BOTH;ds->top=vh;ds->bot=negone;ds->bsil=MAXINT;ds->tsil=MININT;}
  else{sector_t*f=frontsector,*b=backsector;ds->top=ds->bot=0;ds->sil=0;ds->bsil=0;ds->tsil=0;
    if(f->floorheight>b->floorheight){ds->sil=SIL_BOTTOM;ds->bsil=f->floorheight;}else if(b->floorheight>viewz){ds->sil=SIL_BOTTOM;ds->bsil=MAXINT;}
    if(f->ceilingheight<b->ceilingheight){ds->sil|=SIL_TOP;ds->tsil=f->ceilingheight;}else if(b->ceilingheight<viewz){ds->sil|=SIL_TOP;ds->tsil=MININT;}
    if(b->ceilingheight<=f->floorheight){ds->bot=negone;ds->bsil=MAXINT;ds->sil|=SIL_BOTTOM;}
    if(b->floorheight>=f->ceilingheight){ds->top=vh;ds->tsil=MININT;ds->sil|=SIL_TOP;}
    wh=b->ceilingheight/65536.0-vz;wl=b->floorheight/65536.0-vz;if(f->ceilingpic==skyflatnum&&b->ceilingpic==skyflatnum)wt=wh;
    mf=wl!=wb||b->floorpic!=f->floorpic||b->lightlevel!=f->lightlevel;mc=wh!=wt||b->ceilingpic!=f->ceilingpic||b->lightlevel!=f->lightlevel;
    if(b->ceilingheight<=f->floorheight||b->floorheight>=f->ceilingheight)mc=mf=1;
    if(wh<wt){tt=texturetranslation[sidedef->toptexture];tm=linedef->flags&ML_DONTPEGTOP?wt:wh+textureheight[sidedef->toptexture]/65536.0;}
    if(wl>wb){bt=texturetranslation[sidedef->bottomtexture];bm=linedef->flags&ML_DONTPEGBOTTOM?wt:wl;}
    tm+=ro;bm+=ro;if(sidedef->midtexture&&lastop+(stop-start+1)<openings+MAXOPEN){masked=1;ds->mask=lastop-start;for(int x=start;x<=stop;x++)ds->mask[x]=1;lastop+=stop-start+1;}}
  if(frontsector->floorheight>=viewz)mf=0;if(frontsector->ceilingheight<=viewz&&frontsector->ceilingpic!=skyflatnum)mc=0;
  cplane=(vp_t*)ceilingplane;fplane=(vp_t*)floorplane;
  if(mc&&cplane){cplane=checkplane(cplane,start,stop);ceilingplane=(visplane_t*)cplane;}else mc=mc&&cplane;if(mf&&fplane){fplane=checkplane(fplane,start,stop);floorplane=(visplane_t*)fplane;}else mf=mf&&fplane;
  himg_t*im=mid?HR_Tex(mid):0,*it=tt?HR_Tex(tt):0,*ib=bt?HR_Tex(bt):0;float bl=walllight();double iz=S_iz0+start*S_izs,uz=S_uz0+start*S_uzs;
  for(int x=start;x<=stop;x++,iz+=S_izs,uz+=S_uzs){if(iz<1e-6)iz=1e-6;double sc=focal*iz,u=uz/iz;int cc=clc[x],fc=flc[x];
    int yl=icl(cy-wt*sc);if(yl<cc+1)yl=cc+1;if(mc){int a=cc+1,b=yl-1;if(b>=fc)b=fc-1;if(a<=b){cplane->top[x]=a;cplane->bottom[x]=b;}}
    int yh=icl(cy-wb*sc)-1;if(yh>=fc)yh=fc-1;if(mf){int a=yh+1,b=fc-1;if(a<=cc)a=cc+1;if(a<=b){fplane->top[x]=a;fplane->bottom[x]=b;}}
    int l=lightof(bl,(float)(sc/RK),1);float du=(float)fabs((uz+S_uzs)/(iz+S_izs>1e-6?iz+S_izs:1e-6)-u);
    if(!backsector){if(im)wallcol(im,x,yl,yh,u,du,mm,sc,l);clc[x]=viewheight;flc[x]=-1;continue;}
    if(wh<wt){int m=icl(cy-wh*sc)-1;if(m>=fc)m=fc-1;if(m>=yl){if(it)wallcol(it,x,yl,m,u,du,tm,sc,l);clc[x]=m;}else clc[x]=yl-1;}else if(mc)clc[x]=yl-1;
    if(wl>wb){int m=icl(cy-wl*sc);if(m<=clc[x])m=clc[x]+1;if(m<=yh){if(ib)wallcol(ib,x,m,yh,u,du,bm,sc,l);flc[x]=m;}else flc[x]=yh+1;}else if(mf)flc[x]=yh+1;}
  int n=stop-start+1;
  if(((ds->sil&SIL_TOP)||masked)&&!ds->top&&lastop+n<openings+MAXOPEN){memcpy(lastop,clc+start,n*2);ds->top=lastop-start;lastop+=n;}
  if(((ds->sil&SIL_BOTTOM)||masked)&&!ds->bot&&lastop+n<openings+MAXOPEN){memcpy(lastop,flc+start,n*2);ds->bot=lastop-start;lastop+=n;}
  if(!ds->top)ds->top=negone;if(!ds->bot)ds->bot=vh;
  if(masked&&!(ds->sil&SIL_TOP)){ds->sil|=SIL_TOP;ds->tsil=MININT;}if(masked&&!(ds->sil&SIL_BOTTOM)){ds->sil|=SIL_BOTTOM;ds->bsil=MAXINT;}dsp++;}
static void maskedseg(ds_t*ds,int x1,int x2){curline=ds->line;frontsector=curline->frontsector;backsector=curline->backsector;if(!backsector)return;int t=texturetranslation[curline->sidedef->midtexture];himg_t*im=HR_Tex(t);float bl=walllight();double mid;
  if(curline->linedef->flags&ML_DONTPEGBOTTOM){fixed_t f=frontsector->floorheight>backsector->floorheight?frontsector->floorheight:backsector->floorheight;mid=(f+(double)textureheight[t])/65536.0-vz;}
  else{fixed_t c=frontsector->ceilingheight<backsector->ceilingheight?frontsector->ceilingheight:backsector->ceilingheight;mid=c/65536.0-vz;}mid+=curline->sidedef->rowoffset/65536.0;
  for(int x=x1;x<=x2;x++){if(!ds->mask[x])continue;ds->mask[x]=0;double iz=ds->iz0+x*ds->izs;if(iz<1e-6)continue;double sc=focal*iz,u=(ds->uz0+x*ds->uzs)/iz;u-=floor(u/im->lw)*im->lw;
    float tpp=im->h[0]/(float)im->lh/sc;int m=mipof(im,&tpp);maskcol(im,x,ds->top[x]+1,ds->bot[x]-1,u*im->w[m]/im->lw,tpp,m,cy-mid*sc,sc,lightof(bl,(float)(sc/RK),1),0);}}

/* ---------- sprites ---------- */
typedef struct{float scale;int x1,x2,lump,flip,light,mode;double left,top,gzt;fixed_t gx,gy,gz;float rad,shy,shr;int nsort;}vs_t;
#define MAXVS 2048
static vs_t vis[MAXVS];static vs_t*vsort[MAXVS];static int nvis;
static float sprlight;
static const unsigned char glow[]={SPR_BAL1,SPR_BAL2,SPR_BAL7,SPR_PLSS,SPR_PLSE,SPR_BFS1,SPR_BFE1,SPR_BFE2,SPR_TFOG,SPR_IFOG,SPR_APLS,SPR_APBX};
void R_ProjectSprite(mobj_t*t){double X=t->x,Y=t->y,Z=t->z;angle_t an=t->angle;
  if(interp_ok&&t->otic==ticid&&abs(t->x-t->ox)<(64<<16)&&abs(t->y-t->oy)<(64<<16)){float f=web_ifr;X=t->ox+((double)t->x-t->ox)*f;Y=t->oy+((double)t->y-t->oy)*f;Z=t->oz+((double)t->z-t->oz)*f;an=t->oa+(int)((int)(t->angle-t->oa)*f);}
  double dx=X/65536-vx,dy=Y/65536-vy,tz=dx*vcos+dy*vsin,tx=dx*vsin-dy*vcos;if(tz<4||fabs(tx)>tz*4)return;if(t==viewplayer->mo&&!web_camera)return;
  spritedef_t*sd=&sprites[t->sprite];if((t->frame&FF_FRAMEMASK)>=sd->numframes)return;spriteframe_t*sf=&sd->spriteframes[t->frame&FF_FRAMEMASK];unsigned rot=0;
  if(sf->rotate==1){angle_t a=(angle_t)(int64_t)(atan2(dy,dx)/(2*M_PI)*4294967296.0);rot=(a-an+(unsigned)(ANG45/2)*9)>>29;}
  int l=sf->lump[rot];double sc=focal/tz,left=cx+(tx-spriteoffset[l]/65536.0)*sc,right=left+spritewidth[l]/65536.0*sc;int x1=(int)ceil(left-.5),x2=(int)ceil(right-.5)-1;if(x1>=RW||x2<0||x1>x2||nvis>=MAXVS)return;
  vs_t*v=&vis[nvis++];v->scale=sc;v->x1=x1<0?0:x1;v->x2=x2>=RW?RW-1:x2;v->lump=l;v->flip=sf->flip[rot];v->left=left;v->gx=(fixed_t)X;v->gy=(fixed_t)Y;v->gz=(fixed_t)Z;v->gzt=Z/65536+spritetopoffset[l]/65536.0;v->top=cy-(v->gzt-vz)*sc;
  v->mode=0;if(t->flags&MF_SHADOW)v->mode=1;v->light=(t->frame&FF_FULLBRIGHT)?256:lightof(sprlight,(float)(sc/RK),1);if(fixedlight)v->light=fixedlight;
  if(!v->mode)for(int i=0;i<sizeof glow;i++)if(t->sprite==glow[i])v->mode=2;
  // sombra no chao, so para o que anda
  v->shr=0;if((t->flags&(MF_SHOOTABLE|MF_SOLID))&&!(t->flags&MF_SPAWNCEILING)&&v->mode==0){double fl=t->floorz/65536.0,h=vz-fl;if(h>4&&Z/65536-fl<96){v->shr=t->radius/65536.0*1.15*sc;if(v->shr>90*RK)v->shr=0;v->rad=(tx*sc+cx);v->shy=cy+h*sc;v->nsort=(int)(v->shr*h/tz);}}}
void R_AddSprites(sector_t*s){if(s->validcount==validcount)return;s->validcount=validcount;sprlight=baselight(s->lightlevel);for(mobj_t*t=s->thinglist;t;t=t->snext)R_ProjectSprite(t);}
static int vcmp(const void*a,const void*b){const vs_t*x=*(vs_t**)a,*y=*(vs_t**)b;return x->scale<y->scale?-1:x->scale>y->scale?1:x<y?-1:1;}
static void drawvis(vs_t*s,short*ct,short*cb){himg_t*im=HR_Lump(firstspritelump+s->lump);float tpp=im->w[0]/(float)im->lw/s->scale;int m=mipof(im,&tpp);double du=im->w[m]/(double)im->lw/s->scale;
  for(int x=s->x1;x<=s->x2;x++){double U=(x+.5-s->left)*du;if(s->flip)U=im->w[m]-U;maskcol(im,x,ct[x]+1,cb[x]-1,U,tpp,m,s->top,s->scale,s->light,s->mode);}}
static void drawsprite(vs_t*s){static short cb[MAXW],ct[MAXW];int x1=s->x1,x2=s->x2,shw=s->shr>1.5f;if(shw){int a=(int)(s->rad-s->shr),b=(int)(s->rad+s->shr);if(a<0)a=0;if(b>=RW)b=RW-1;if(a<x1)x1=a;if(b>x2)x2=b;}
  for(int x=x1;x<=x2;x++)cb[x]=ct[x]=-2;fixed_t gzt=(fixed_t)(s->gzt*65536);
  for(ds_t*d=dsp-1;d>=dsegs;d--){if(d->x1>x2||d->x2<x1||(!d->sil&&!d->mask))continue;int a=d->x1<x1?x1:d->x1,b=d->x2>x2?x2:d->x2;float hi=d->s1>d->s2?d->s1:d->s2,lo=d->s1>d->s2?d->s2:d->s1;
    if(hi<s->scale||(lo<s->scale&&!R_PointOnSegSide(s->gx,s->gy,d->line))){if(d->mask){int p=a<s->x1?s->x1:a,q=b>s->x2?s->x2:b;if(p<=q)maskedseg(d,p,q);}continue;}
    int sil=d->sil;if(s->gz>=d->bsil)sil&=~SIL_BOTTOM;if(gzt<=d->tsil)sil&=~SIL_TOP;
    if(sil&1)for(int x=a;x<=b;x++)if(cb[x]==-2)cb[x]=d->bot[x];if(sil&2)for(int x=a;x<=b;x++)if(ct[x]==-2)ct[x]=d->top[x];}
  for(int x=x1;x<=x2;x++){if(cb[x]==-2)cb[x]=viewheight;if(ct[x]==-2)ct[x]=-1;}
  if(shw){float ry=s->nsort<1?1:s->nsort;for(int x=(int)(s->rad-s->shr);x<=(int)(s->rad+s->shr);x++){if(x<x1||x>x2)continue;float k=(x-s->rad)/s->shr,h=1-k*k;if(h<=0)continue;h=sqrtf(h)*ry;int y0=(int)(s->shy-h),y1=(int)(s->shy+h);if(y0<=ct[x])y0=ct[x]+1;if(y1>=cb[x])y1=cb[x]-1;
      for(int y=y0;y<=y1;y++){float q=(y-s->shy)/ry,e=1-k*k-q*q;if(e<=0)continue;px_t*p=fb+y*RW+x;int l=256-(int)(120*(e>.6f?1:e/.6f));*p=LIT(*p,l);}}}
  drawvis(s,ct,cb);}
static void drawpsprites(void){viewplayer->mo->subsector->sector;sprlight=baselight(viewplayer->mo->subsector->sector->lightlevel);int inv=viewplayer->powers[pw_invisibility]>128||(viewplayer->powers[pw_invisibility]&8);
  for(int i=0;i<NUMPSPRITES;i++){pspdef_t*p=&viewplayer->psprites[i];if(!p->state)continue;spritedef_t*sd=&sprites[p->state->sprite];if((p->state->frame&FF_FRAMEMASK)>=sd->numframes)continue;spriteframe_t*sf=&sd->spriteframes[p->state->frame&FF_FRAMEMASK];int l=sf->lump[0];
    double sx=p->sx,sy=p->sy;if(interp_ok&&p->otic==ticid){sx=p->ox+((double)p->sx-p->ox)*web_ifr;sy=p->oy+((double)p->sy-p->oy)*web_ifr;}
    vs_t v;memset(&v,0,sizeof v);v.scale=RK;v.lump=l;v.flip=sf->flip[0];v.left=cx+(sx/65536-160-spriteoffset[l]/65536.0)*RK;v.top=cy-(100.5-(sy-spritetopoffset[l])/65536)*RK;
    v.x1=(int)ceil(v.left-.5);v.x2=(int)ceil(v.left+spritewidth[l]/65536.0*RK-.5)-1;if(v.x1<0)v.x1=0;if(v.x2>=RW)v.x2=RW-1;
    v.mode=inv?1:0;v.light=(p->state->frame&FF_FULLBRIGHT)?256:lightof(sprlight,3,1);if(fixedlight)v.light=fixedlight;drawvis(&v,negone,vh);}}
static void drawmasked(void){for(int i=0;i<nvis;i++)vsort[i]=&vis[i];qsort(vsort,nvis,sizeof*vsort,vcmp);for(int i=0;i<nvis;i++)drawsprite(vsort[i]);
  for(ds_t*d=dsp-1;d>=dsegs;d--)if(d->mask)maskedseg(d,d->x1,d->x2);if(!viewangleoffset&&!web_camera)drawpsprites();}

/* ---------- quadro ---------- */
static fixed_t camz;static double camf;
static boolean camhit(intercept_t*in){line_t*l=in->d.line;if(l->flags&ML_TWOSIDED&&l->backsector){P_LineOpening(l);if(openbottom<camz-(4<<16)&&opentop>camz+(4<<16))return true;}camf=in->frac/65536.0;return false;}
extern int P_FrameOldViewz(void);
void R_ClearClipSegs(void);void R_RenderBSPNode(int);
void R_RenderPlayerView(player_t*p){if(setsizeneeded)R_ExecuteSetViewSize();if(!planes){planes=malloc(sizeof(vp_t)*MAXPLANES);for(int i=0;i<MAXW;i++)negone[i]=-1;}
  viewplayer=p;mobj_t*m=p->mo;double X=m->x,Y=m->y,Z=p->viewz;viewangle=m->angle;
  static fixed_t *sv;static int svn;
  if(interp_ok&&m->otic==ticid&&abs(m->x-m->ox)<(64<<16)&&abs(m->y-m->oy)<(64<<16)){X=m->ox+((double)m->x-m->ox)*web_ifr;Y=m->oy+((double)m->y-m->oy)*web_ifr;Z=p->oviewz+((double)p->viewz-p->oviewz)*web_ifr;viewangle=m->oa+(int)((int)(m->angle-m->oa)*web_ifr);}
  viewangle+=viewangleoffset;double a=viewangle/4294967296.0*2*M_PI;vcos=cos(a);vsin=sin(a);
  if(web_camera){camz=(fixed_t)Z+(14<<16);camf=1;double D=104*65536.0;P_PathTraverse((fixed_t)X,(fixed_t)Y,(fixed_t)(X-vcos*D),(fixed_t)(Y-vsin*D),PT_ADDLINES,camhit);D*=camf;if(camf<1)D-=10*65536;if(D<0)D=0;X-=vcos*D;Y-=vsin*D;Z+=14*65536.0*(D/(104*65536.0));
    sector_t*s=R_PointInSubsector((fixed_t)X,(fixed_t)Y)->sector;if(Z>s->ceilingheight-(4<<16))Z=s->ceilingheight-(4<<16);if(Z<s->floorheight+(4<<16))Z=s->floorheight+(4<<16);}
  viewx=(fixed_t)X;viewy=(fixed_t)Y;viewz=(fixed_t)Z;vx=X/65536;vy=Y/65536;vz=Z/65536;extralight=p->extralight;fixedlight=0;fixedinv=0;if(p->fixedcolormap){fixedlight=256;fixedinv=p->fixedcolormap==32;}
  framecount++;validcount++;fuzzp=(int)(leveltime*5);
  if(svn<numsectors){sv=realloc(sv,numsectors*8);svn=numsectors;}
  if(interp_ok)for(int i=0;i<numsectors;i++){sector_t*s=&sectors[i];sv[i*2]=s->floorheight;sv[i*2+1]=s->ceilingheight;if(abs(s->floorheight-s->of)<(16<<16))s->floorheight=s->of+(fixed_t)((s->floorheight-s->of)*web_ifr);if(abs(s->ceilingheight-s->oc)<(16<<16))s->ceilingheight=s->oc+(fixed_t)((s->ceilingheight-s->oc)*web_ifr);}
  for(int i=0;i<RW;i++){flc[i]=vh[i]=viewheight;clc[i]=-1;}lastplane=planes;lastop=openings;dsp=dsegs;nvis=0;
  R_ClearClipSegs();R_RenderBSPNode(numnodes-1);drawplanes();drawmasked();
  if(interp_ok)for(int i=0;i<numsectors;i++){sectors[i].floorheight=sv[i*2];sectors[i].ceilingheight=sv[i*2+1];}
  if(fixedinv)for(int i=0,n=RW*viewheight;i<n;i++){px_t c=fb[i];unsigned g=((c&255)*77+(c>>8&255)*150+(c>>16&255)*29)>>8;g=255-g;g=g*g>>8;fb[i]=g|g<<8|g<<16|0xff000000u;}}

/* ---------- sobras da interface antiga ---------- */
int numsprites;spritedef_t*sprites;
void R_FillBackScreen(void){}void R_DrawViewBorder(void){}void R_VideoErase(unsigned o,int c){}
