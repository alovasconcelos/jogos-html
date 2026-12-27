// Sistema, arquivos, som, musica e laco principal para WebAssembly.
// DEU RUIM (Useless Bytes Project), derivado do codigo GPL do DOOM. Licenca: GNU GPL v2.
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <stdarg.h>
#include <ctype.h>
#include <math.h>
#include "doomdef.h"
#include "doomstat.h"
#include "dstrings.h"
#include "d_main.h"
#include "d_net.h"
#include "d_event.h"
#include "g_game.h"
#include "i_system.h"
#include "i_sound.h"
#include "i_video.h"
#include "m_menu.h"
#include "m_misc.h"
#include "m_random.h"
#include "r_local.h"
#include "p_local.h"
#include "s_sound.h"
#include "sounds.h"
#include "st_stuff.h"
#include "hu_stuff.h"
#include "wi_stuff.h"
#include "f_finale.h"
#include "am_map.h"
#include "v_video.h"
#include "w_wad.h"
#include "z_zone.h"
#include "r_hi.h"
#include "web.h"
#include "opl3.h"
void G_BuildTiccmd(ticcmd_t*);

int web_newmode,web_wait,web_res,web_bright;double web_ms;
/* ---------- sistema ---------- */
void I_Error(char*e,...){char b[512];va_list a;va_start(a,e);vsnprintf(b,512,e,a);va_end(a);host_log(b,1);__builtin_trap();}
int I_GetTime(void){return(int)(web_ms*35/1000);}
byte*I_ZoneBase(int*s){*s=24<<20;return malloc(*s);}
void I_Quit(void){host_quit();D_StartTitle();}
static ticcmd_t emptycmd;ticcmd_t*I_BaseTiccmd(void){return&emptycmd;}
void I_WaitVBL(int c){}void I_Tactile(int a,int b,int c){}void I_BeginRead(void){}void I_EndRead(void){}void I_StartTic(void){}void I_StartFrame(void){}
void I_UpdateNoBlit(void){}void I_FinishUpdate(void){}void I_ReadScreen(byte*b){}void I_Init(void){}
void I_SetPalette(byte*p){}
/* ---------- rede: so um jogador ---------- */
static doomcom_t dcom;doomcom_t*doomcom=&dcom;doomdata_t*netbuffer=&dcom.data;ticcmd_t netcmds[MAXPLAYERS][BACKUPTICS];int maketic,ticdup=1;
void NetUpdate(void){}void D_QuitNetGame(void){}
void D_CheckNetGame(void){consoleplayer=displayplayer=0;playeringame[0]=true;netgame=false;}
/* ---------- WAD na memoria ---------- */
lumpinfo_t*lumpinfo;int numlumps;static byte*wad;static int wadlen;static int*wsort;static int*hnext,hhead[1024];
static unsigned wh(const char*s){unsigned h=5381;for(int i=0;i<8&&s[i];i++)h=h*33^toupper((unsigned char)s[i]);return h&1023;}
static int wcmp(const void*a,const void*b){lumpinfo_t*x=&lumpinfo[*(int*)a],*y=&lumpinfo[*(int*)b];return x->position!=y->position?(x->position<y->position?-1:1):x->size<y->size?-1:x->size>y->size;}
static void W_AddMem(byte*p,int len){wad=p;wadlen=len;wadinfo_t*h=(wadinfo_t*)p;numlumps=h->numlumps;filelump_t*f=(filelump_t*)(p+h->infotableofs);lumpinfo=calloc(numlumps,sizeof*lumpinfo);wsort=malloc(numlumps*4);hnext=malloc(numlumps*4);memset(hhead,-1,sizeof hhead);
  for(int i=0;i<numlumps;i++){lumpinfo[i].position=f[i].filepos;lumpinfo[i].size=f[i].size;for(int k=0;k<8;k++){lumpinfo[i].name[k]=toupper((unsigned char)f[i].name[k]);if(!f[i].name[k])break;}wsort[i]=i;unsigned q=wh(lumpinfo[i].name);hnext[i]=hhead[q];hhead[q]=i;}
  qsort(wsort,numlumps,4,wcmp);}
int W_InWad(void*p){return(byte*)p>=wad&&(byte*)p<wad+wadlen;}
int W_LumpOf(void*p){int o=(byte*)p-wad,a=0,b=numlumps-1;while(a<b){int m=(a+b+1)/2;if(lumpinfo[wsort[m]].position<=o)a=m;else b=m-1;}return wsort[a];}
int W_CheckNumForName(char*n){char u[9]={0};for(int i=0;i<8&&n[i];i++)u[i]=toupper((unsigned char)n[i]);for(int i=hhead[wh(u)];i>=0;i=hnext[i])if(!memcmp(lumpinfo[i].name,u,8))return i;return-1;}
int W_GetNumForName(char*n){int i=W_CheckNumForName(n);if(i<0)I_Error("W_GetNumForName: %s nao encontrado",n);return i;}
int W_LumpLength(int l){return lumpinfo[l].size;}
void W_ReadLump(int l,void*d){memcpy(d,wad+lumpinfo[l].position,lumpinfo[l].size);}
void*W_CacheLumpNum(int l,int t){if((unsigned)l>=numlumps)I_Error("W_CacheLumpNum: %i",l);return wad+lumpinfo[l].position;}
void*W_CacheLumpName(char*n,int t){return W_CacheLumpNum(W_GetNumForName(n),t);}
/* ---------- arquivos salvos ---------- */
boolean M_WriteFile(char const*n,void*p,int l){host_save(n,p,l);return true;}
int M_ReadFile(char const*n,byte**b){int l=host_loadlen(n);if(l<=0)return 0;*b=Z_Malloc(l+4,PU_STATIC,0);host_load(n,*b);return l;}
int web_exists(char*n,char*desc){int l=host_loadlen(n);if(l<=0)return 0;byte*b=malloc(l+4);host_load(n,b);memcpy(desc,b,24);desc[23]=0;free(b);return 1;}
void M_SaveDefaults(void){}
/* ---------- efeitos ---------- */
void I_SetChannels(void){}int I_GetSfxLumpNum(sfxinfo_t*s){char n[9];sprintf(n,"ds%s",s->name);return W_CheckNumForName(n);}
int I_StartSound(int id,int vol,int sep,int pitch,int pri){int l=S_sfx[id].lumpnum;if(l<0)return 0;return host_sfx(l,W_CacheLumpNum(l,0),lumpinfo[l].size,vol,sep,pitch);}
void I_StopSound(int h){host_sfxstop(h);}int I_SoundIsPlaying(int h){return host_sfxon(h);}void I_UpdateSoundParams(int h,int v,int s,int p){host_sfxset(h,v,s,p);}

/* ---------- musica: sequenciador MIDI/MUS sobre o emulador OPL3 da Nuke.YKT ---------- */
static opl3_chip opl;static byte*gen;static int mvol=15,mpaused,mplay,mloop,isMus;static byte*song;static int songlen;
typedef struct{byte*p,*end;unsigned next;byte st;int done;}trk_t;static trk_t trk[64];static int ntrk,divi;static double usq,tickpos,spt,acc;
typedef struct{int prog,vol,expr,pan,bend;}ch_t;static ch_t ch[16];
typedef struct{int on,ch,note,key,inst,vel,age,fine,rel;byte*v;}vo_t;static vo_t vo[18];static int vage;
static const byte opm[9]={0,1,2,8,9,10,16,17,18};
static void ow(int bank,int r,int v){OPL3_WriteRegBuffered(&opl,bank<<8|r,v);}
static void vfreq(int i,int on){vo_t*v=&vo[i];double n=v->note+(ch[v->ch].bend-8192)/8192.0*2+v->fine/32.0;double f=440*pow(2,(n-69)/12);int b=0;double fn=f*1048576/49716;while(fn>1023&&b<7){fn/=2;b++;}int F=(int)(fn+.5);if(F>1023)F=1023;ow(i/9,0xa0+i%9,F&255);ow(i/9,0xb0+i%9,(on?32:0)|b<<2|F>>8);}
static void vvol(int i){vo_t*v=&vo[i];byte*d=v->v;double a=(v->vel/127.0)*(ch[v->ch].vol/127.0)*(ch[v->ch].expr/127.0);int at=a<=0?63:(int)(-20*log10(a)*1.15/.75+.5);int c=(d[12]&63)+at;if(c>63)c=63;ow(i/9,0x43+opm[i%9],(d[11]&0xc0)|c);
  int m=d[5]&63;if(d[6]&1){m+=at;if(m>63)m=63;}ow(i/9,0x40+opm[i%9],(d[4]&0xc0)|m);int p=ch[v->ch].pan;ow(i/9,0xc0+i%9,(d[6]&15)|(p<44?16:p>84?32:48));}
static void vstart(int c,int note,int vel,int inst,int fixed,byte*d,int second,int fine2){int b=-1,ba=-1;for(int i=0;i<18;i++)if(!vo[i].on){int g=vage-vo[i].rel;if(b<0||g>ba){b=i;ba=g;}}
  if(b<0){for(int i=0;i<18;i++){int g=vage-vo[i].age;if(g>ba){ba=g;b=i;}}vfreq(b,0);}
  vo_t*v=&vo[b];v->on=1;v->ch=c;v->key=note;v->vel=vel;v->inst=inst;v->age=vage++;v->v=d;v->note=fixed>=0?fixed:note+(short)(d[14]|d[15]<<8);while(v->note<0)v->note+=12;while(v->note>108)v->note-=12;v->fine=fine2;
  int k=b/9,o=opm[b%9];ow(k,0xb0+b%9,0);
  // voz: modulador {trem,ataque,sust,onda,escala,nivel} retorno portadora {...}
  ow(k,0x20+o,d[0]);ow(k,0x60+o,d[1]);ow(k,0x80+o,d[2]);ow(k,0xe0+o,d[3]);ow(k,0x23+o,d[7]);ow(k,0x63+o,d[8]);ow(k,0x83+o,d[9]);ow(k,0xe3+o,d[10]);vvol(b);vfreq(b,1);}
static void noteoff(int c,int n){for(int i=0;i<18;i++)if(vo[i].on&&vo[i].ch==c&&vo[i].key==n){vo[i].on=0;vo[i].rel=vage++;vfreq(i,0);}}
static void noteon(int c,int n,int vel){if(!vel){noteoff(c,n);return;}noteoff(c,n);int in=c==9?(n>=35&&n<=81?128+n-35:-1):ch[c].prog;if(in<0||!gen)return;byte*g=gen+8+in*36;int fl=g[0]|g[1]<<8;int fx=c==9||(fl&1)?g[3]:-1;vstart(c,n,vel,in,fx,g+4,0,0);if(fl&4)vstart(c,n,vel,in,fx,g+20,1,(g[2]>>1)-64);}
static void alloff(void){for(int i=0;i<18;i++){vo[i].on=0;vfreq(i,0);}}
static void ctl(int c,int k,int v){if(k==7)ch[c].vol=v;else if(k==11)ch[c].expr=v;else if(k==10)ch[c].pan=v;else if(k==121){ch[c].bend=8192;ch[c].expr=127;}else if(k==120||k==123){for(int i=0;i<18;i++)if(vo[i].on&&vo[i].ch==c){vo[i].on=0;vo[i].rel=vage++;vfreq(i,0);}return;}else return;for(int i=0;i<18;i++)if(vo[i].on&&vo[i].ch==c)vvol(i);}
static void bend(int c,int v){ch[c].bend=v;for(int i=0;i<18;i++)if(vo[i].on&&vo[i].ch==c)vfreq(i,1);}
static unsigned vl(trk_t*t){unsigned v=0;while(t->p<t->end){byte b=*t->p++;v=v<<7|(b&127);if(!(b&128))break;}return v;}
static unsigned be(byte*p,int n){unsigned v=0;while(n--)v=v<<8|*p++;return v;}
static void mreset(void){alloff();for(int i=0;i<16;i++){ch[i].prog=0;ch[i].vol=100;ch[i].expr=127;ch[i].pan=64;ch[i].bend=8192;}tickpos=0;acc=0;
  if(isMus){ntrk=1;trk[0].p=song+(song[6]|song[7]<<8);trk[0].end=song+songlen;trk[0].next=0;trk[0].done=0;spt=49716/140.0;for(int i=0;i<16;i++)trk[1].st=0;return;}
  divi=be(song+12,2);if(!divi)divi=96;usq=500000;spt=usq/1e6/divi*49716;byte*p=song+8+be(song+4,4);ntrk=0;while(p+8<song+songlen&&ntrk<64){int l=be(p+4,4);if(!memcmp(p,"MTrk",4)){trk_t*t=&trk[ntrk++];t->p=p+8;t->end=p+8+l;t->st=0;t->done=0;t->next=vl(t);}p+=8+l;}}
static byte musvel[16];
static void musev(trk_t*t){for(;;){if(t->p>=t->end){t->done=1;return;}byte e=*t->p++;int c=e&15,ty=e>>4&7;c=c==15?9:c>=9?c+1:c;
  if(ty==0)noteoff(c,*t->p++&127);else if(ty==1){byte n=*t->p++;if(n&128)musvel[c]=*t->p++&127;noteon(c,n&127,musvel[c]?musvel[c]:100);}else if(ty==2)bend(c,*t->p++*64);else if(ty==3){int k=*t->p++;ctl(c,k==10||k==11?123:121,0);}
  else if(ty==4){int k=*t->p++,v=*t->p++;if(k==0)ch[c].prog=v&127;else ctl(c,k==3?7:k==4?10:k==5?11:0,v&127);}else if(ty==6){t->done=1;return;}
  if(e&128){t->next+=vl(t);return;}}}
static void midev(trk_t*t){if(t->p>=t->end){t->done=1;return;}byte b=*t->p;if(b&128){t->p++;if(b<0xf0)t->st=b;}else b=t->st;int c=b&15;
  switch(b>>4){case 8:noteoff(c,t->p[0]&127);t->p+=2;break;case 9:noteon(c,t->p[0]&127,t->p[1]&127);t->p+=2;break;case 10:t->p+=2;break;case 11:ctl(c,t->p[0],t->p[1]&127);t->p+=2;break;case 12:ch[c].prog=*t->p++&127;break;case 13:t->p++;break;case 14:bend(c,t->p[0]|t->p[1]<<7);t->p+=2;break;
    case 15:if(b==0xff){int k=*t->p++;unsigned l=vl(t);if(k==0x51){usq=be(t->p,3);spt=usq/1e6/divi*49716;}if(k==0x2f){t->done=1;return;}t->p+=l;}else{unsigned l=vl(t);t->p+=l;}break;default:t->done=1;return;}
  t->next+=vl(t);}
EXPORT("music") float*music(int n){static float out[2*4096];static short tmp[2];float g=mvol/15.f*2.6f/32768;if(n>4096)n=4096;if(!mplay||mpaused){memset(out,0,sizeof out);return mplay?out:0;}
  for(int i=0;i<n;i++){if(acc<=0){for(;;){unsigned mn=~0u;int k=-1;for(int j=0;j<ntrk;j++)if(!trk[j].done&&trk[j].next<mn){mn=trk[j].next;k=j;}
        if(k<0){if(mloop){double keep=acc;mreset();acc=keep+spt*8;}else{mplay=0;alloff();acc=1e9;}break;}
        if(mn>tickpos){acc+=(mn-tickpos)*spt;tickpos=mn;if(acc>0)break;continue;}
        if(isMus)musev(&trk[k]);else midev(&trk[k]);}}
    acc-=1;OPL3_Generate(&opl,tmp);out[i*2]=tmp[0]*g;out[i*2+1]=tmp[1]*g;}return out;}
void I_SetMusicVolume(int v){if(v<16)mvol=v;}void I_PauseSong(int h){mpaused=1;}void I_ResumeSong(int h){mpaused=0;}
int I_RegisterSong(void*d){song=d;songlen=lumpinfo[W_LumpOf(d)].size;isMus=!memcmp(d,"MUS\x1a",4);if(!isMus&&memcmp(d,"MThd",4))song=0;return 1;}
void I_PlaySong(int h,int loop){if(!song)return;OPL3_Reset(&opl,49716);ow(1,5,1);ow(0,1,32);int l=W_CheckNumForName("GENMIDI");gen=l<0?0:W_CacheLumpNum(l,0);mloop=loop;mpaused=0;mplay=1;mreset();}
void I_StopSong(int h){mplay=0;}void I_UnRegisterSong(int h){}

/* ---------- entrada ---------- */
#define NEV 64
static event_t evq[NEV];static int evh,evt;static int mx,mb,mbold;float web_fwd,web_side,web_turn;int web_btn;
void D_PostEvent(event_t*e){evq[evh]=*e;evh=(evh+1)&(NEV-1);}
EXPORT("key") void w_key(int down,int k){event_t e={down?ev_keydown:ev_keyup,k,0,0};if(((evh+1)&(NEV-1))!=evt)D_PostEvent(&e);}
EXPORT("mouse") void w_mouse(int dx,int b){mx+=dx;mb=b;}
EXPORT("analog") void w_analog(float f,float s,float t,int b){web_fwd=f;web_side=s;web_turn=t;web_btn=b;}
void D_ProcessEvents(void){if(mx||mb!=mbold){event_t e={ev_mouse,mb,mx*4,0};mx=0;mbold=mb;if(!menuactive)G_Responder(&e);}
  while(evt!=evh){event_t e=evq[evt];evt=(evt+1)&(NEV-1);if(M_Responder(&e))continue;G_Responder(&e);}}

/* ---------- quadro e laco ---------- */
extern gamestate_t wipegamestate;extern boolean advancedemo,setsizeneeded;extern int screenblocks;extern char*pagename;
void D_DoAdvanceDemo(void);void D_PageDrawer(void);void R_ExecuteSetViewSize(void);
void wipe_Grab(int);void wipe_Begin(void);int wipe_Step(int);
static int wiping;extern boolean inhelpscreens;
static void overlay(void){if(paused){V_Dim(0,0,RW,RH,120);V_BigC(80,"Pausa");}M_Drawer();}
static void display(void){if(setsizeneeded)R_ExecuteSetViewSize();int w=gamestate!=wipegamestate&&!web_newmode;if(w)wipe_Grab(0);web_newmode=0;
  switch(gamestate){case GS_LEVEL:if(!gametic)break;R_RenderPlayerView(&players[displayplayer]);if(automapactive){V_Dim(0,0,RW,viewheight,84);AM_Drawer();}ST_Drawer(viewheight==RH,true);HU_Drawer();break;
    case GS_INTERMISSION:web_palette=0;WI_Drawer();break;case GS_FINALE:web_palette=0;F_Drawer();break;case GS_DEMOSCREEN:web_palette=0;D_PageDrawer();break;}
  wipegamestate=gamestate;if(w){wipe_Grab(1);wipe_Begin();wiping=1;wipe_Step(1);}overlay();}
static void tic(void){D_ProcessEvents();G_BuildTiccmd(&netcmds[consoleplayer][maketic%BACKUPTICS]);if(advancedemo)D_DoAdvanceDemo();interp_ok=0;M_Ticker();G_Ticker();gametic++;maketic++;}
// devolve 1 enquanto espera as imagens da fase
EXPORT("frame") int w_frame(double dt,int pend){static double ac2;web_pending=pend;web_ms+=dt;if(web_wait){if(pend>0)return 1;web_wait=0;ac2=1;}
  ac2+=dt*35/1000;if(ac2>5)ac2=5;
  if(wiping){int n=(int)ac2;if(!n)return 2;ac2-=n;if(web_newmode||wipe_Step(n))wiping=0;M_Ticker();while(menuactive&&evt!=evh){event_t e=evq[evt];evt=(evt+1)&(NEV-1);M_Responder(&e);}M_Drawer();return 0;}
  while(ac2>=1){ac2-=1;tic();if(web_wait)return 1;}
  web_ifr=(float)ac2;S_UpdateSounds(players[consoleplayer].mo);display();return 0;}
EXPORT("fbptr") px_t*w_fb(void){return fb;}EXPORT("fbw") int w_w(void){return RW;}EXPORT("fbh") int w_h(void){return RH;}EXPORT("palette") int w_p(void){return web_palette;}
EXPORT("mode") void w_mode(int k,int w){V_SetMode(k,w);}
// 1 menu, 2 jogando, 4 mapa, 8 mensagem, 16 pausa, 32 demonstracao, 64 digitando
extern int messageToPrint,saveStringEnter;
EXPORT("state") int w_state(void){return(menuactive?1:0)|(gamestate==GS_LEVEL&&usergame&&!demoplayback?2:0)|(automapactive?4:0)|(messageToPrint?8:0)|(paused?16:0)|(demoplayback?32:0)|(saveStringEnter?64:0);}
EXPORT("alloc") void*w_alloc(int n){return malloc(n);}
extern int mouseSensitivity,showMessages,screenSize,numChannels;
EXPORT("cfg") void w_cfg(int k,int v){switch(k){case 0:snd_SfxVolume=v;break;case 1:snd_MusicVolume=v;break;case 2:mouseSensitivity=v;break;case 3:showMessages=v;break;case 4:screenblocks=v;screenSize=v-3;break;case 5:web_res=v;break;case 6:web_camera=v;break;case 7:web_smooth=v;break;case 8:web_bright=v;break;}}
extern int key_right,key_left,key_up,key_down,key_strafeleft,key_straferight,key_fire,key_use,key_strafe,key_speed,mousebfire,mousebstrafe,mousebforward,joybfire,joybstrafe,joybuse,joybspeed;
void P_Init(void);void R_Init(void);
EXPORT("start") void w_start(byte*p,int len){
  W_AddMem(p,len);gamemode=W_CheckNumForName("MAP01")>=0?commercial:W_CheckNumForName("E4M1")>=0?retail:W_CheckNumForName("E3M1")>=0?registered:shareware;
  key_right=KEY_RIGHTARROW;key_left=KEY_LEFTARROW;key_up='w';key_down='s';key_strafeleft='a';key_straferight='d';key_fire=KEY_RCTRL;key_use='e';key_strafe=KEY_RALT;key_speed=KEY_RSHIFT;mousebfire=0;mousebstrafe=3;mousebforward=2;joybfire=joybstrafe=joybuse=joybspeed=4;
  numChannels=16;if(!screenblocks)screenblocks=10;startskill=sk_medium;startepisode=startmap=1;
  Z_Init();V_Init();V_SetMode(4,1280);M_Init();R_Init();HR_Init();P_Init();D_CheckNetGame();S_Init(snd_SfxVolume,snd_MusicVolume);HU_Init();{extern char*mapnames[];if(W_CheckNumForName("DEURUIM")<0)for(int i=0;i<36;i++){char*s=malloc(5);memcpy(s,mapnames[i],4);s[4]=0;mapnames[i]=s;}}ST_Init();D_StartTitle();}
EXPORT("warp") void w_warp(int e,int m,int s){G_DeferedInitNew(s,e,m);}
EXPORT("volume") void w_vol(void){S_SetSfxVolume(snd_SfxVolume);S_SetMusicVolume(snd_MusicVolume);}
// depuracao: posicao e estado do jogador
EXPORT("dbg") int w_dbg(int k){player_t*p=&players[0];if(!p->mo)return-1;switch(k){case 0:return p->mo->x>>16;case 1:return p->mo->y>>16;case 2:return p->health;case 3:return gameepisode*10+gamemap;case 4:return gametic;case 5:return p->killcount;case 6:return gamestate;case 7:return (unsigned)p->mo->angle>>24;}return 0;}
EXPORT("dbgset") void w_dset(int x,int y,int a){mobj_t*m=players[0].mo;P_TeleportMove(m,x<<16,y<<16);m->z=m->floorz;m->angle=(unsigned)a<<24;}
void V_MarkRect(int a,int b,int c,int d){}void M_ScreenShot(void){}int usegamma;void W_Reload(void){}
EXPORT("dbgexit") void w_dexit(void){G_ExitLevel();}
