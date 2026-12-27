#!/usr/bin/env python3
# Gera src/ a partir do codigo original da id Software (linuxdoom-1.10) mais os arquivos de new/.
import re,os,shutil,sys
O=sys.argv[1] if len(sys.argv)>1 else '/home/claude/src/doom-id/linuxdoom-1.10';D='src';shutil.rmtree(D,ignore_errors=True);os.makedirs(D)
drop='i_main.c i_net.c i_sound.c i_system.c i_video.c d_net.c w_wad.c v_video.c f_wipe.c r_draw.c r_segs.c r_plane.c d_french.h d_englsh.h'.split()
S={f:open(O+'/'+f,encoding='latin1').read() for f in os.listdir(O) if f.endswith(('.c','.h')) and f not in drop}
def cut(f,*names,new=''):
    for n in names:
        s=S[f];m=None
        for q in re.finditer(r'(?m)^(?:[A-Za-z_][\w \t\*]*\n)?(?:[\w\*]+[ \t\*]+)*'+n+r'[ \t]*\n?[ \t]*\(',s):
            i=s.index('(',q.start());d=0
            while True:
                d+=s[i]=='(';d-=s[i]==')';i+=1
                if d==0:break
            j=re.match(r'(?:\s|//.*)*\{',s[i:])
            if j: m=q;k=i+j.end()-1;break
        if not m: print('!! nao achei',f,n);continue
        d=0;k0=k
        while True:
            d+=s[k]=='{';d-=s[k]=='}';k+=1
            if d==0:break
        S[f]=s[:m.start()]+new+s[k:]
def rep(f,a,b,n=1,rx=False):
    c=len(re.findall(a,S[f])) if rx else S[f].count(a)
    if c==0: print('!! sem trecho',f,repr(a)[:70]);return
    S[f]=re.sub(a,b,S[f]) if rx else S[f].replace(a,b)
def app(f,t): S[f]+='\n'+t+'\n'
def pre(f,t): S[f]=t+'\n'+S[f]
# --- tipos e limites
rep('doomtype.h','#include <values.h>','''#include <limits.h>
#define MAXCHAR ((char)0x7f)
#define MAXSHORT ((short)0x7fff)
#define MAXINT ((int)0x7fffffff)
#define MAXLONG ((long)0x7fffffff)
#define MINCHAR ((char)0x80)
#define MINSHORT ((short)0x8000)
#define MININT ((int)0x80000000)
#define MINLONG ((long)0x80000000)''')
rep('doomdef.h','VERSION =  110','VERSION =  109')
rep('p_local.h','MAXINTERCEPTS	128','MAXINTERCEPTS	4096')
for f in('p_enemy.c','p_map.c'): rep(f,r'#define MAXSPECIALCROSS\s+8','#define MAXSPECIALCROSS 256',rx=True)
rep('p_spec.c','#define MAXLINEANIMS            64','#define MAXLINEANIMS 4096')
rep('p_spec.h','#define MAXBUTTONS		16','#define MAXBUTTONS 128')
rep('p_spec.h','#define MAXPLATS		30','#define MAXPLATS 1024');rep('p_spec.h','#define MAXCEILINGS		30','#define MAXCEILINGS 1024')
rep('r_bsp.c','#define MAXSEGS		32','#define MAXSEGS 1400')
rep('g_game.c','#define SAVEGAMESIZE	0x2c000','#define SAVEGAMESIZE 0x200000')
# --- campos para interpolar quadros
rep('p_mobj.h','struct mobj_s*	tracer;	','struct mobj_s*	tracer;	\n    fixed_t ox,oy,oz; angle_t oa; int otic; // posicao no tique anterior')
rep('p_pspr.h','fixed_t	sy;\n','fixed_t	sy;\n    fixed_t ox,oy; int otic;\n')
rep('d_player.h','boolean		didsecret;	\n\n} player_t;','boolean		didsecret;	\n    fixed_t oviewz;\n} player_t;')
rep('r_defs.h','struct line_s**	lines;	// [linecount] size','struct line_s**	lines;	// [linecount] size\n    fixed_t of,oc;')
rep('p_tick.c','		\n    for (i=0 ; i<MAXPLAYERS ; i++)\n	if (playeringame[i])\n	    P_PlayerThink','    P_Snap ();\n    for (i=0 ; i<MAXPLAYERS ; i++)\n	if (playeringame[i])\n	    P_PlayerThink')
rep('p_tick.c','//\n// P_Ticker\n//','''// guarda as posicoes do tique anterior, para desenhar quadros intermediarios
void P_Snap (void)
{
    thinker_t* t; int i,j; player_t* p=&players[consoleplayer];
    interp_ok=1; ticid++;
    for (t=thinkercap.next ; t!=&thinkercap ; t=t->next)
	if (t->function.acp1==(actionf_p1)P_MobjThinker)
	{ mobj_t* m=(mobj_t*)t; m->ox=m->x; m->oy=m->y; m->oz=m->z; m->oa=m->angle; m->otic=ticid; }
    for (i=0 ; i<numsectors ; i++) { sectors[i].of=sectors[i].floorheight; sectors[i].oc=sectors[i].ceilingheight; }
    p->oviewz=p->viewz;
    for (j=0 ; j<NUMPSPRITES ; j++) { pspdef_t* q=&p->psprites[j]; q->ox=q->sx; q->oy=q->sy; q->otic=ticid; }
}

//
// P_Ticker
//''')
rep('p_tick.c','#include "doomstat.h"','#include "doomstat.h"\n#include "r_hi.h"')
rep('p_saveg.c','	    mobj->target = NULL;','	    mobj->target = NULL; mobj->tracer = NULL; mobj->otic = 0;')
# --- d_main: so o que o navegador usa
cut('d_main.c','D_PostEvent','D_ProcessEvents','D_Display','D_DoomLoop','D_AddFile','IdentifyVersion','FindResponseFile','D_DoomMain')
rep('d_main.c','extern  boolean         demorecording;','')
rep('d_main.c',r'#include <(sys/\w+|unistd|fcntl)\.h>','',rx=True)
# --- argumentos: nenhum
app('m_argv.c','');rep('m_argv.c','int		myargc;','int		myargc=0;')
# --- renderizador
cut('r_main.c','R_ScaleFromGlobalAngle','R_InitTextureMapping','R_InitLightTables','R_SetViewSize','R_ExecuteSetViewSize','R_SetupFrame','R_RenderPlayerView','R_InitPointToAngle','R_InitTables','R_PointToDist')
rep('r_main.c',r'(?s)int			viewangleoffset;.*?void \(\*spanfunc\) \(void\);','fixed_t*		finecosine = &finesine[FINEANGLES/4];\n',rx=True)
rep('r_main.c',r'(?m)^boolean\s+setsizeneeded;\nint\s+setblocks;\nint\s+setdetail;','',rx=True)
cut('r_main.c','R_Init',new='void R_Init (void) { R_InitData (); R_SetViewSize (screenblocks, 0); R_InitSkyMap (); }')
cut('r_bsp.c','R_ClearDrawSegs','R_AddLine','R_CheckBBox')
rep('r_bsp.c',r'(?s)seg_t\*		curline;.*?drawseg_t\*	ds_p;','',rx=True)
rep('r_bsp.c',r'(?s)int	checkcoord\[12\]\[4\] =.*?\n\};','',rx=True)
rep('r_bsp.c',r'(?s)typedef	struct\n\{\n    int	first;.*?cliprange_t;','extern sector_t *frontsector,*backsector; extern visplane_t *floorplane,*ceilingplane; typedef struct { int first,last; } cliprange_t; void R_AddLine(seg_t*); boolean R_CheckBBox(fixed_t*);',rx=True)
S['r_things.c']=S['r_things.c'][:S['r_things.c'].index('//\n// GAME FUNCTIONS')]+'void R_InitSprites (char** namelist) { R_InitSpriteDefs (namelist); }\n'
rep('r_things.c',r'(?s)fixed_t		pspritescale;.*?//\n// INITIALIZATION','//\n// INITIALIZATION',rx=True)
rep('r_things.c','spritedef_t*	sprites;\nint		numsprites;','')
cut('r_data.c','R_GenerateComposite','R_GenerateLookup','R_GetColumn','R_InitColormaps','R_DrawColumnInCache')
cut('r_data.c','R_PrecacheLevel',new='void R_PrecacheLevel (void) { HR_FreeLevel (); HR_LevelStart (); web_wait = 1; interp_ok = 0; }')
rep('r_data.c','    R_InitColormaps ();','');rep('r_data.c',r'(?s)    // Precalculate whatever possible.*?R_GenerateLookup \(i\);','',rx=True)
rep('r_data.c','#include "r_data.h"','#include "r_data.h"\n#include "r_hi.h"\nextern int web_wait;')
rep('r_data.c',r'(?s)    //	Really complex printing shit.*?printf\("\\x8.*?;	?\n','',rx=True);rep('r_data.c',r'\n\tif \(!\(i&63\)\)\n\t    printf \("\."\);','',rx=True)
rep('r_data.c',r'\tpatchlookup\[i\] = W_CheckNumForName \(name\);','\tpatchlookup[i] = W_CheckNumForName (name);',rx=True)
rep('r_sky.c','#include "r_sky.h"','#include "r_sky.h"\n')
# --- animacoes e chaves que a fase pode precisar
app('p_spec.c','''void P_SwitchPrecache (unsigned char* tex);
void P_AnimPrecache (unsigned char* tex, unsigned char* flat)
{
    anim_t* a; int i;
    for (a=anims ; a<lastanim ; a++)
    {
	unsigned char* p=a->istexture?tex:flat; int on=0;
	for (i=0 ; i<a->numpics ; i++) on|=p[a->basepic+i];
	if (on) for (i=0 ; i<a->numpics ; i++) p[a->basepic+i]=1;
    }
    P_SwitchPrecache (tex);
}''')
app('p_switch.c','''void P_SwitchPrecache (unsigned char* tex)
{
    int i;
    for (i=0 ; i<numswitches*2 ; i+=2)
	if (switchlist[i]>=0 && (tex[switchlist[i]]||tex[switchlist[i+1]])) tex[switchlist[i]]=tex[switchlist[i+1]]=1;
}''')
rep('p_switch.c','R_TextureNumForName(alphSwitchList[i].name1)','R_CheckTextureNumForName(alphSwitchList[i].name1)');rep('p_switch.c','R_TextureNumForName(alphSwitchList[i].name2)','R_CheckTextureNumForName(alphSwitchList[i].name2)')
rep('p_switch.c','	if (switchlist[i] == texTop)','	if (switchlist[i] < 0) continue;\n	if (switchlist[i] == texTop)')
# --- barra de status
cut('st_stuff.c','ST_refreshBackground',new='''void ST_refreshBackground(void)
{
    int m=UX/RK,h;
    if (st_statusbaron)
    {
	if (UX) { V_Tile("FLAT23",ST_Y*RK,RH,120); V_Dim(0,ST_Y*RK,RW,ST_Y*RK+RK,60); }
	V_LumpDraw(ST_X,ST_Y,W_GetNumForName("STBAR"));
    }
    else
    {   // tela cheia: so os numeros, nos cantos
	void ST_num(int x,int n,int pct);
	h=plyr->health; ST_num(-m+50,h,1); ST_num(-m+112,plyr->armorpoints,1);
	if (weaponinfo[plyr->readyweapon].ammo!=am_noammo) ST_num(312+m,plyr->ammo[weaponinfo[plyr->readyweapon].ammo],0);
    }
}
void ST_num(int x,int n,int pct)
{
    int y=178,w;
    if (pct) V_DrawPatch(x,y,0,tallpercent);
    if (n<0) n=0;
    do { w=SHORT(tallnum[n%10]->width); x-=w; V_DrawPatch(x,y,0,tallnum[n%10]); n/=10; } while (n);
}''')
rep('st_stuff.c','#include "i_video.h"','#include "m_swap.h"\n#include "i_video.h"\n#include "r_hi.h"')
rep('st_stuff.c','    st_firsttime = st_firsttime || refresh;','    st_firsttime = true;')
rep('st_stuff.c',r'\tpal = \(byte \*\) W_CacheLumpNum.*?\n\tI_SetPalette \(pal\);','\tweb_palette = palette;',rx=True)
rep('st_stuff.c','    screens[4] = (byte *) Z_Malloc(ST_WIDTH*ST_HEIGHT, PU_STATIC, 0);','')
rep('st_lib.c',r'V_CopyRect\(.*?\);',';',rx=True)
# --- textos
rep('hu_stuff.h',"#define HU_FONTEND	'_'","#define HU_FONTEND	255")
rep('hu_stuff.c','	hu_font[i] = (patch_t *) W_CacheLumpName(buffer, PU_STATIC);','	hu_font[i] = W_CheckNumForName(buffer)<0 ? NULL : (patch_t *) W_CacheLumpName(buffer, PU_STATIC);')
rep('hu_lib.c','c = toupper(l->l[i]);','c = D_Up(l->l[i]);');rep('hu_lib.c',"	    && c <= '_')","	    && l->f[c - l->sc])");rep('hu_lib.c','    x = l->x;\n    for','    x = l->x - UX/RK + 3;\n    for')
rep('hu_lib.c','V_DrawPatchDirect(x, l->y,','V_DrawPatchDirect(x, l->y+2,')
cut('hu_lib.c','HUlib_eraseTextLine',new='void HUlib_eraseTextLine(hu_textline_t* l) { if (l->needsupdate) l->needsupdate--; }')
rep('hu_lib.c','#include "hu_lib.h"','#include "hu_lib.h"\n#include "r_hi.h"')
cut('hu_stuff.c','HU_Responder',new='boolean HU_Responder(event_t *ev) { return false; }')
rep('hu_stuff.c','#define HU_TITLEHEIGHT	1','#define HU_TITLEHEIGHT	1\nchar* HU_MapName(void) { extern char* mapnames[]; extern char* mapnames2[]; char* s=gamemode==commercial?mapnames2[gamemap-1]:mapnames[(gameepisode-1)*9+gamemap-1]; return s; }')
# --- menus em texto
rep('m_menu.c','    char	name[10];','    char*	name;')
rep('m_menu.c','V_DrawPatchDirect (72,28,0,W_CacheLumpName("M_LOADG",PU_CACHE));','V_BigC(26,"Carregar");');rep('m_menu.c','V_DrawPatchDirect (72,28,0,W_CacheLumpName("M_SAVEG",PU_CACHE));','V_BigC(26,"Salvar");')
for a,b in [("M_NGAME","Novo jogo"),("M_OPTION","Opções"),("M_LOADG","Carregar"),("M_SAVEG","Salvar"),("M_RDTHIS","Ajuda"),("M_QUITG","Sair"),("M_EPI1","Surto no Posto"),("M_EPI2","Laboratórios Militares"),("M_EPI3","Horizonte de Eventos"),("M_EPI4","Impacto Duplo"),
  ("M_JKILL","Pega leve comigo"),("M_ROUGH","Só um sustinho"),("M_HURT","Agora vai"),("M_ULTRA","Me vê o completo"),("M_NMARE","Deu ruim mesmo!"),
  ("M_SFXVOL","Efeitos"),("M_MUSVOL","Música")]: rep('m_menu.c','"%s",'%a,'"%s",'%b)
rep('m_menu.c',r'(?s)enum\n\{\n    endgame,.*?opt_end\n\} options_e;','enum { endgame, resol, tela, camera, filtro, brilho, messages, mousesens, option_empty2, soundvol, opt_end } options_e;\nvoid M_Res(int c);void M_Cam(int c);void M_Fil(int c);void M_Bri(int c);',rx=True)
rep('m_menu.c',r'(?s)menuitem_t OptionsMenu\[\]=\n\{.*?\n\};','''menuitem_t OptionsMenu[]=
{
    {1,"Encerrar partida",M_EndGame,'e'},
    {2,"Resolução",M_Res,'r'},
    {2,"Tela",M_SizeDisplay,'t'},
    {2,"Câmera",M_Cam,'c'},
    {2,"Filtro",M_Fil,'f'},
    {2,"Brilho",M_Bri,'b'},
    {2,"Mensagens",M_ChangeMessages,'m'},
    {2,"Mouse",M_ChangeSensitivity,'m'},
    {-1,"",0},
    {1,"Som",M_Sound,'s'}
};''',rx=True)
rep('m_menu.c','    M_DrawOptions,\n    60,37,','    M_DrawOptions,\n    60,34,')
cut('m_menu.c','M_DrawOptions',new='''void M_Val(int i,char* s) { int w=M_StringWidth(s); M_WriteText(OptionsDef.x+232-w,OptionsDef.y+LINEHEIGHT*i+5,s); }
void M_DrawOptions(void)
{
    static char* br[]={"NORMAL","+1","+2","+3","+4"}; char t[24];
    V_BigC(10,"Opções");
    if (web_res) sprintf(t,"%dx%d",RW,RH); else sprintf(t,"AUTO (%dx%d)",RW,RH);
    M_Val(resol,t);
    M_Val(tela,screenblocks>10?"SEM BARRA":"COM BARRA");
    M_Val(camera,web_camera?"3ª PESSOA":"1ª PESSOA");
    M_Val(filtro,web_smooth?"SUAVE":"PIXELADO");
    M_Val(brilho,br[web_bright]);
    M_Val(messages,showMessages?"SIM":"NÃO");
    M_DrawThermo(OptionsDef.x+136,OptionsDef.y+LINEHEIGHT*mousesens+2,10,mouseSensitivity);
}
void M_Res(int c) { web_res=(web_res+(c?1:6))%7; host_cfg(5,web_res); }
void M_Cam(int c) { web_camera^=1; host_cfg(6,web_camera); }
void M_Fil(int c) { web_smooth^=1; host_cfg(7,web_smooth); }
void M_Bri(int c) { web_bright=(web_bright+(c?1:4))%5; host_cfg(8,web_bright); }
''')
rep('m_menu.c','#include "m_menu.h"','#include "m_menu.h"\n#include "r_hi.h"\n#include "web.h"\nextern int web_res,web_bright;\nchar* HU_MapName(void);')
rep('m_menu.c','V_DrawPatchDirect (60,38,0,W_CacheLumpName("M_SVOL",PU_CACHE));','V_BigC(34,"Som");')
rep('m_menu.c','V_DrawPatchDirect (94,2,0,W_CacheLumpName("M_DOOM",PU_CACHE));','if (gamestate!=GS_DEMOSCREEN || W_CheckNumForName("DEURUIM")<0) V_DrawPatchDirect (160,4,0,W_CacheLumpName("M_DOOM",PU_CACHE));')
rep('m_menu.c','    97,64,','    97,76,')
rep('m_menu.c','	    y += SHORT(hu_font[0]->height);\n	}\n	return;','	    y += SHORT(hu_font[0]->height);\n	}\n	if (messageNeedsInput) { y += 8; V_Big (100,y,"Sim"); V_Big (184,y,"Não"); }\n	return;')
rep('m_menu.c','V_DrawPatchDirect (96,14,0,W_CacheLumpName("M_NEWG",PU_CACHE));','');rep('m_menu.c','V_DrawPatchDirect (54,38,0,W_CacheLumpName("M_SKILL",PU_CACHE));','V_BigC(30,"Qual é o tamanho do estrago?");')
rep('m_menu.c','V_DrawPatchDirect (54,38,0,W_CacheLumpName("M_EPISOD",PU_CACHE));','V_BigC(30,"Onde vai dar ruim?");')
rep('m_menu.c','	    V_DrawPatchDirect (x,y,0,\n			       W_CacheLumpName(currentMenu->menuitems[i].name ,PU_CACHE));','	    V_Big (x,y,currentMenu->menuitems[i].name);')
rep('m_menu.c','    if (currentMenu->routine)\n	currentMenu->routine();         // call Draw routine','    if (currentMenu!=&ReadDef1 && currentMenu!=&ReadDef2) V_Dim(0,0,RW,RH,90);\n    if (currentMenu->routine)\n	currentMenu->routine();         // call Draw routine')
rep('m_menu.c','    if (messageToPrint)\n    {\n	start = 0;','    if (messageToPrint)\n    {\n	V_Dim(0,0,RW,RH,90);\n	start = 0;')
rep('m_menu.c','c = toupper(string[i]) - HU_FONTSTART;','c = D_Up(string[i]) - HU_FONTSTART;');rep('m_menu.c','c = toupper(c) - HU_FONTSTART;','c = D_Up(c) - HU_FONTSTART;')
rep('m_menu.c','if (c < 0 || c >= HU_FONTSIZE)','if (c < 0 || c >= HU_FONTSIZE || !hu_font[c])');rep('m_menu.c','if (c < 0 || c>= HU_FONTSIZE)','if (c < 0 || c>= HU_FONTSIZE || !hu_font[c])')
rep('m_menu.c','if (ch-HU_FONTSTART < 0 || ch-HU_FONTSTART >= HU_FONTSIZE)',"if (ch-HU_FONTSTART < 0 || ch-HU_FONTSTART >= HU_FONTSIZE || !hu_font[ch-HU_FONTSTART])")
rep('m_menu.c',"ch == 'n' || ch == 'y'","ch == 'n' || ch == 'y' || ch == 's'");rep('m_menu.c','	menuactive = messageLastMenuActive;\n	messageToPrint = 0;\n	if (messageRoutine)',"	if (ch == 's') ch = 'y';\n	menuactive = messageLastMenuActive;\n	messageToPrint = 0;\n	if (messageRoutine)")
rep('m_menu.c',"if (ch != 'y')","if (ch != 'y' && ch != 's')")
rep('m_menu.c',r'\thandle = open \(name.*?\n\tif \(handle == -1\)','\tif (!web_exists (name, savegamestrings[i]))',rx=True)
rep('m_menu.c','	count = read (handle, &savegamestrings[i], SAVESTRINGSIZE);\n	close (handle);\n','')
rep('m_menu.c','	savegamestrings[choice][0] = 0;','	{ int t=leveltime/35; sprintf(savegamestrings[choice],"E%dM%d %d:%02d",gameepisode,gamemap,t/60,t%60); }')
rep('m_menu.c','void M_ReadSaveStrings(void)\n{','int web_exists(char*n,char*desc);\nvoid M_ReadSaveStrings(void)\n{')
rep('m_menu.c',r'#include <(sys/\w+|unistd|fcntl)\.h>','',rx=True)
cut('m_menu.c','M_SizeDisplay',new='void M_SizeDisplay(int c) { screenblocks=screenblocks>10?10:11; screenSize=screenblocks-3; host_cfg(4,screenblocks); R_SetViewSize (screenblocks, 0); }')
cut('m_menu.c','M_ChangeDetail',new='void M_ChangeDetail(int c) { M_Res(1); }')
rep('m_menu.c','    if (!showMessages)\n	players','    host_cfg(3,showMessages);\n    if (!showMessages)\n	players')
rep('m_menu.c','    S_SetSfxVolume(snd_SfxVolume /* *8 */);','    S_SetSfxVolume(snd_SfxVolume); host_cfg(0,snd_SfxVolume);');rep('m_menu.c','    S_SetMusicVolume(snd_MusicVolume /* *8 */);','    S_SetMusicVolume(snd_MusicVolume); host_cfg(1,snd_MusicVolume);')
rep('m_menu.c','	if (mouseSensitivity < 9)\n	    mouseSensitivity++;\n	break;\n    }','	if (mouseSensitivity < 9)\n	    mouseSensitivity++;\n	break;\n    }\n    host_cfg(2,mouseSensitivity);')
rep('m_menu.c','	      currentMenu = &ReadDef2;','	      currentMenu = &ReadDef1;')
rep('m_menu.c','	    usegamma++;\n	    if (usegamma > 4)\n		usegamma = 0;','	    M_Bri(1); usegamma = web_bright;');rep('m_menu.c','	    I_SetPalette (W_CacheLumpName ("PLAYPAL",PU_CACHE));','')
rep('m_menu.c','(gametic%(NUM_QUITMESSAGES-2))+1','gametic%NUM_QUITMESSAGES')
app('m_menu.c','''// toque ou clique no menu, em coordenadas 320x200
EXPORT("tap") void M_Tap(int x,int y)
{
    event_t e={ev_keydown,KEY_ENTER,0,0}; int i,y0;
    if (messageToPrint) { e.data1 = messageNeedsInput ? (x<160?'y':'n') : ' '; D_PostEvent(&e); return; }
    if (!menuactive) return;
    if (currentMenu==&ReadDef1||currentMenu==&ReadDef2) { D_PostEvent(&e); return; }
    if (saveStringEnter) { D_PostEvent(&e); return; }
    y0=currentMenu->y-2; i=(y-y0)/LINEHEIGHT;
    if (y<y0 || i>=currentMenu->numitems) { e.data1 = currentMenu->prevMenu?KEY_BACKSPACE:KEY_ESCAPE; D_PostEvent(&e); return; }
    if (currentMenu->menuitems[i].status==-1) { if(i>0&&currentMenu->menuitems[i-1].status==2) i--; else return; }
    itemOn=i;
    if (currentMenu->menuitems[i].status==2 && (currentMenu==&SoundDef||i==mousesens)) { int cx=currentMenu==&SoundDef?80+8+snd_SfxVolume*8+4:60+136+8+mouseSensitivity*8+4; if(currentMenu==&SoundDef&&i==music_vol) cx=92+snd_MusicVolume*8; e.data1=x<cx?KEY_LEFTARROW:KEY_RIGHTARROW; }
    D_PostEvent(&e);
}''')
# --- mapa
rep('am_map.c','static byte*	fb; 			// pseudo-frame buffer','#include "r_hi.h"\nstatic int	fbdummy;');rep('am_map.c','    fb = screens[0];','')
rep('am_map.c','    f_w = finit_width;\n    f_h = finit_height;','    f_w = RW;\n    f_h = 168*RK;')
cut('am_map.c','AM_clearFB',new='void AM_clearFB(int color) {}');cut('am_map.c','AM_drawCrosshair',new='void AM_drawCrosshair(int color) {}')
rep('am_map.c','#define PUTDOT(xx,yy,cc) fb[(yy)*f_w+(xx)]=(cc)','''    px_t pc=pal32[color&255]; int th=RK>2?RK/2:1,q,r;
#define PUTDOT(xx,yy,cc) for(q=0;q<th;q++)for(r=0;r<th;r++)if((yy)+q<f_h&&(xx)+r<f_w)fb[((yy)+q)*RW+(xx)+r]=pc''')
rep('am_map.c','    static fuck = 0;','    static int fora = 0;');rep('am_map.c','	fprintf(stderr, "fuck %d \\r", fuck++);','	fora++;')
rep('am_map.c','		V_DrawPatch(fx, fy, FB, marknums[i]);','		V_DrawPatch((fx-UX)/RK, fy/RK, FB, marknums[i]);')
rep('am_map.c','    static int lastlevel = -1, lastepisode = -1;','    static int lastlevel = -1, lastepisode = -1, lastw = 0;');rep('am_map.c','    if (lastlevel != gamemap || lastepisode != gameepisode)','    if (lastlevel != gamemap || lastepisode != gameepisode || lastw != RW)');rep('am_map.c','	lastepisode = gameepisode;','	lastepisode = gameepisode; lastw = RW;')
rep('am_map.c','#define AM_FOLLOWKEY	','#define AM_FOLLOWKEY	');
# --- fim de fase
cut('wi_stuff.c','WI_slamBackground',new='void WI_slamBackground(void) { V_Clear(0); V_LumpDraw(0,0,W_LumpOf(bg)); V_Dim(0,0,RW,RH,state==StatCount?150:215); }')
rep('wi_stuff.c','#include "wi_stuff.h"','#include "wi_stuff.h"\n#include "r_hi.h"\n#include "web.h"\nextern char* mapnames[];\nstatic char* lvname(int n);')
cut('wi_stuff.c','WI_drawLF',new='void WI_drawLF(void) { V_BigC(WI_TITLEY+4,lvname(wbs->last)); V_BigC(WI_TITLEY+22,"concluída!"); }')
cut('wi_stuff.c','WI_drawEL',new='void WI_drawEL(void) { V_BigC(WI_TITLEY+4,"Próxima parada:"); V_BigC(WI_TITLEY+22,lvname(wbs->next)); }')
app('wi_stuff.c','static char* lvname(int n) { extern char* mapnames2[]; char* s=gamemode==commercial?mapnames2[n]:mapnames[wbs->epsd*9+n]; char* p=strchr(s,\':\'); return p?p+2:s; }')
rep('wi_stuff.c','    V_DrawPatch(0, 0, 1, bg);','')
for a,b in [('SP_STATSX, SP_STATSY, FB, kills','SP_STATSX, SP_STATSY, "Monstros"'),('SP_STATSX, SP_STATSY+lh, FB, items','SP_STATSX, SP_STATSY+lh, "Itens"'),('SP_STATSX, SP_STATSY+2*lh, FB, sp_secret','SP_STATSX, SP_STATSY+2*lh, "Segredos"'),('SP_TIMEX, SP_TIMEY, FB, time','SP_TIMEX, SP_TIMEY, "Tempo"'),('SCREENWIDTH/2 + SP_TIMEX, SP_TIMEY, FB, par','SCREENWIDTH/2 + SP_TIMEX, SP_TIMEY, "Meta"')]: rep('wi_stuff.c','V_DrawPatch('+a+')','V_Big('+b+')')
rep('wi_stuff.c','if (commercial)','if (gamemode == commercial)')
rep('wi_stuff.c','	printf("Could not place patch on level %d", n+1); ','	;')
# --- final
rep('f_finale.c','#include "hu_stuff.h"\nextern','#include "hu_stuff.h"\n#include "r_hi.h"\nextern')
rep('f_finale.c',r'(?s)    // erase the entire screen to a tiled background.*?V_MarkRect \(0, 0, SCREENWIDTH, SCREENHEIGHT\);','    V_Tile(finaleflat,0,RH,150);',rx=True)
rep('f_finale.c','c = toupper(c) - HU_FONTSTART;','c = D_Up(c) - HU_FONTSTART;');rep('f_finale.c','if (c < 0 || c> HU_FONTSIZE)','if (c < 0 || c>= HU_FONTSIZE || !hu_font[c])')
rep('f_finale.c','	c = toupper(c) - HU_FONTSTART;','	c = D_Up(c) - HU_FONTSTART;') if '	c = toupper(c) - HU_FONTSTART;' in S['f_finale.c'] else None
cut('f_finale.c','F_DrawPatchCol')
rep('f_finale.c',r'(?s)    for \( x=0 ; x<SCREENWIDTH ; x\+\+\).*?x\+scrolled - 320\);\s*\}','''    V_Hires(-scrolled,0,HR_Lump(W_GetNumForName("PFUB2")),0,256);
    V_Hires(320-scrolled,0,HR_Lump(W_GetNumForName("PFUB1")),0,256);
    if (UX) { V_Dim(0,0,UX,RH,0); V_Dim(RW-UX,0,RW,RH,0); }''',rx=True)
rep('f_finale.c','    V_MarkRect (0, 0, SCREENWIDTH, SCREENHEIGHT);\n','')
# --- m_misc: sem arquivos nem capturas
i=S['m_misc.c'].index('//\n// M_WriteFile');S['m_misc.c']=S['m_misc.c'][:i]
rep('m_misc.c',r'#include <(sys/\w+|unistd|fcntl)\.h>','',rx=True);rep('m_misc.c','c = toupper(*string) - HU_FONTSTART;','c = D_Up(*string) - HU_FONTSTART;');rep('m_misc.c','if (c < 0 || c> HU_FONTSIZE)','if (c < 0 || c>= HU_FONTSIZE || !hu_font[c])')
app('m_misc.c','int usemouse,usejoystick;');rep('m_misc.c','#include "m_misc.h"','#include "m_misc.h"\nint D_Up(int c);')
# --- jogo
rep('g_game.c','    save_p = savebuffer = screens[1]+0x4000; ','    { static byte* sb; if (!sb) sb=malloc(SAVEGAMESIZE+65536); save_p = savebuffer = sb; }')
rep('g_game.c','    length = M_ReadFile (savename, &savebuffer); ','    length = M_ReadFile (savename, &savebuffer); if (!length) return;')
rep('g_game.c','    forward += mousey; ','''    if (gamekeydown[KEY_UPARROW]) forward += forwardmove[speed];
    if (gamekeydown[KEY_DOWNARROW]) forward -= forwardmove[speed];
    {
	extern float web_fwd,web_side,web_turn; extern int web_btn;
	forward += (int)(web_fwd*forwardmove[1]); side += (int)(web_side*sidemove[1]); cmd->angleturn -= (short)(web_turn*angleturn[1]);
	if (web_btn&1) cmd->buttons |= BT_ATTACK;
	if (web_btn&2) cmd->buttons |= BT_USE;
	if (web_btn&12)
	{   // proxima arma (4) ou anterior (8), na ordem do teclado
	    static int last; player_t* p=&players[consoleplayer]; int w=p->pendingweapon==wp_nochange?p->readyweapon:p->pendingweapon,k,o[]={0,7,1,2,8,3,4,5,6},n=9,at=0;
	    if (leveltime-last>6||leveltime<last)
	    {
		last=leveltime; for (k=0;k<n;k++) if (o[k]==w) at=k;
		for (k=1;k<n;k++)
		{
		    int c=o[(at+((web_btn&4)?k:n-k))%n];
		    if (c==7) { if (p->weaponowned[7]) { cmd->buttons|=BT_CHANGE; break; } continue; }
		    if (c==0 && p->weaponowned[7]) continue;
		    if (p->weaponowned[c] && (c==0||p->ammo[weaponinfo[c].ammo]>0)) { cmd->buttons|=BT_CHANGE|(c<<BT_WEAPONSHIFT); break; }
		}
	    }
	}
    }''')
rep('g_game.c','    speed = gamekeydown[key_speed] || joybuttons[joybspeed];','    speed = !gamekeydown[key_speed]; // corre sempre; Shift anda')
rep('g_game.c','	mousex = ev->data2*(mouseSensitivity+5)/10; ','	mousex += ev->data2*(mouseSensitivity+5)/10; ')
rep('g_game.c','R_FillBackScreen ();','')
rep('g_game.c',r'\(gamemode == commercial\)\s*\|\| \( gamemode == pack_tnt \)\s*\|\| \( gamemode == pack_plut \)','gamemode == commercial',rx=True) # pack_plut vale o mesmo que retail
rep('g_game.c','	if (gamekeydown[\'1\'+i]) ','	if (gamekeydown[\'1\'+i]) ')
# --- memoria: ponteiros para dentro do WAD nao pertencem a zona
rep('z_zone.c','    block = (memblock_t *) ( (byte *)ptr - sizeof(memblock_t));','    if (W_InWad(ptr)) return;\n    block = (memblock_t *) ( (byte *)ptr - sizeof(memblock_t));')
rep('z_zone.c','#include "z_zone.h"','#include "z_zone.h"\nint W_InWad(void* p);')
rep('z_zone.h',r'(?s)#define Z_ChangeTag\(p,t\) \\\n\{ \\.*?\n\};','#define Z_ChangeTag(p,t) Z_ChangeTag2(p,t)',rx=True)
# --- textos e mensagens de saida
rep('dstrings.h',r'(?s)#ifdef FRENCH.*?#endif','#include "d_portug.h"',rx=True)
i=S['dstrings.c'].index('char* endmsg');j=S['dstrings.c'].index('};',i)
S['dstrings.c']=S['dstrings.c'][:i]+'char* endmsg[]=\n{\n  QUITMSG,\n  "Os monstros vão achar\\nque ganharam.",\n  "Seu computador tem\\ncoisa pior do que isso.",\n  "Vai largar a espingarda\\njusto agora?",\n  "Lá fora também\\nestá dando ruim.",\n  "Só mais uma fase.\\nVocê sabe que quer."\n};\nint endmsgs_fim;\n'+S['dstrings.c'][j+2:]
rep('dstrings.h',r'#define NUM_QUITMESSAGES\s+\d+','#define NUM_QUITMESSAGES 6',rx=True)
# --- prototipos das acoes (o WebAssembly confere assinaturas)
two=set(re.findall(r'(?m)^(?:void\s+)?(A_\w+)\s*\n?\(\s*player_t\*',S['p_pspr.c']))
S['info.c']=re.sub(r'void (A_\w+)\s*\(\);',lambda m:'void %s(%s);'%(m[1],'void*,void*' if m[1] in two else 'void*'),S['info.c'])
S['info.c']=re.sub(r'\{(A_\w+)\}',r'{(void*)\1}',S['info.c'])
rep('sounds.c','#include "doomtype.h"','#include "doomtype.h"') 
for f in S: 
    t=S[f];t=re.sub(r'(?ms)^static const char\s*rcsid\[\].*?;\s*?\n','',t);t=t.replace('extern int errno;','').replace('#include <errnos.h>','')
    open(D+'/'+f,'w',encoding='latin1').write(t)
mp='\n'.join('#define %sHUSTR_%d "Fase %d"'%(p,i,i) for p in('','P','T') for i in range(1,33))
for f in os.listdir('new'):
    t=open('new/'+f,encoding='utf8').read().replace('@MAPAS@',mp)
    if f.endswith(('.c','.h')): open(D+'/'+f,'w',encoding='latin1').write(t)
for f in('opl3.c','opl3.h'): shutil.copy('/home/claude/tools/Nuked-OPL3/'+f if os.path.isdir('/home/claude/tools/Nuked-OPL3') else 'opl/'+f,D)
