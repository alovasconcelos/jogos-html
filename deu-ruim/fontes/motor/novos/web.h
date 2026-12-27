// Ponte entre o jogo e o navegador. DEU RUIM (Useless Bytes Project). GNU GPL v2.
#ifndef __WEB__
#define __WEB__
#define EXPORT(n) __attribute__((export_name(n)))
#define IMPORT(n) __attribute__((import_module("host"),import_name(n)))
IMPORT("want") int host_want(int kind,int id,const char*name);
IMPORT("log") void host_log(const char*s,int err);
IMPORT("sfx") int host_sfx(int lump,const void*data,int len,int vol,int sep,int pitch);
IMPORT("sfxset") void host_sfxset(int h,int vol,int sep,int pitch);
IMPORT("sfxstop") void host_sfxstop(int h);
IMPORT("sfxon") int host_sfxon(int h);
IMPORT("save") void host_save(const char*n,const void*p,int len);
IMPORT("loadlen") int host_loadlen(const char*n);
IMPORT("load") void host_load(const char*n,void*p);
IMPORT("quit") void host_quit(void);
IMPORT("cfg") void host_cfg(int k,int v);
extern int web_newmode;
extern int screenblocks;
int W_LumpOf(void*p);
void P_AnimPrecache(unsigned char*tex,unsigned char*flat);
#endif
