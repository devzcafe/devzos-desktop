/* devzOS's own sounds: charger, battery, USB, internet and login. make-sounds.py makes the files. Included by devz-shell.c only.
   What is plugged in comes straight from the kernel, so a sound is there at once. */
#include <sys/socket.h>
#include <linux/netlink.h>
#include <time.h>
#include <errno.h>
static gint64 hush; /* no sounds before this moment: after sleep everything is found again */
static gboolean sleep_check(gpointer d);
static void sound(const char *n,const char *group){ sleep_check(NULL); if(!opti("sounds",1)||!opti(group,1)||g_get_monotonic_time()<hush) return; char *f=g_strdup_printf(DATA"/sounds/%s.wav",n),*a[]={"pw-play","--media-role=Notification",f,NULL}; g_spawn_async(NULL,a,NULL,G_SPAWN_SEARCH_PATH|G_SPAWN_STDOUT_TO_DEV_NULL|G_SPAWN_STDERR_TO_DEV_NULL,NULL,NULL,NULL,NULL); g_free(f); }

/* ---- charger and battery: called with every reading */
static void bat_sound(void){ static int was=-1; int now=bst; if(was>=0&&was!=now){ if(was==B_USE) sound("charge","snd_power"); else if(now==B_USE) sound("unplug","snd_power"); else if(now==B_PLUG&&blev>=95) sound("full","snd_power"); } was=now; }

/* ---- USB. What is built in (camera, Bluetooth) comes and goes by itself and stays silent. One sound for a hub full of things */
static GHashTable *usb_fixed; static gint64 usb_last;
static void usb_sound(const char *n){ gint64 t=g_get_monotonic_time(); if(t-usb_last>1500000) sound(n,"snd_usb"); usb_last=t; }
static gboolean usb_builtin(const char *dev){ char *f=g_strdup_printf("/sys%s/removable",dev),*t=NULL; gboolean y=g_file_get_contents(f,&t,NULL,NULL)&&g_str_has_prefix(t,"fixed"); g_free(t); g_free(f); return y; }
static void usb_scan(void){ usb_fixed=g_hash_table_new_full(g_str_hash,g_str_equal,g_free,NULL); GDir *d=g_dir_open("/sys/bus/usb/devices",0,NULL); const char *n; while(d&&(n=g_dir_read_name(d))){ char *l=g_strdup_printf("/sys/bus/usb/devices/%s",n),*r=realpath(l,NULL); if(r&&g_str_has_prefix(r,"/sys/")&&usb_builtin(r+4)) g_hash_table_add(usb_fixed,g_strdup(r+4)); free(r); g_free(l);} if(d) g_dir_close(d); }
static gboolean bat_soon(gpointer d){ (void)d; bat_watch(NULL); return FALSE; }
static void uevent(const char *b,gsize n){ const char *act="",*sub="",*type="",*dev=""; for(const char *p=b;p<b+n;p+=strlen(p)+1){ if(g_str_has_prefix(p,"ACTION=")) act=p+7; else if(g_str_has_prefix(p,"SUBSYSTEM=")) sub=p+10; else if(g_str_has_prefix(p,"DEVTYPE=")) type=p+8; else if(g_str_has_prefix(p,"DEVPATH=")) dev=p+8; }
  if(!strcmp(sub,"power_supply")){ g_timeout_add(120,bat_soon,NULL); return; } if(strcmp(sub,"usb")||strcmp(type,"usb_device")) return;
  if(!strcmp(act,"add")){ if(usb_builtin(dev)) g_hash_table_add(usb_fixed,g_strdup(dev)); else usb_sound("usb_in"); } else if(!strcmp(act,"remove")&&!g_hash_table_remove(usb_fixed,dev)) usb_sound("usb_out"); }
static gboolean uevents(int fd,GIOCondition c,gpointer d){ (void)c;(void)d; char b[8193]; struct sockaddr_nl a; for(;;){ socklen_t l=sizeof a; ssize_t n=recvfrom(fd,b,sizeof b-1,MSG_DONTWAIT,(struct sockaddr*)&a,&l); if(n<=0) return n<0&&(errno==EAGAIN||errno==EINTR||errno==ENOBUFS); b[n]=0; if(a.nl_pid==0) uevent(b,n); } } /* pid 0: only the kernel itself */
static void unmounted(GVolumeMonitor *v,GMount *m,gpointer d){ (void)v;(void)d; GFile *r=g_mount_get_root(m); char *p=g_file_get_path(r); if(p&&(g_str_has_prefix(p,"/media/")||g_str_has_prefix(p,"/run/media/"))) usb_sound("eject"); g_free(p); g_object_unref(r); }

/* ---- internet: only a change that lasts */
static int net_up; static guint net_id; static gboolean net_settled(gpointer d){ (void)d; static int was=-1; net_id=0; if(was>=0&&was!=net_up) sound(net_up?"net_on":"net_off","snd_net"); was=net_up; return FALSE; }
static void net_sound(void){ if(net_id) g_source_remove(net_id); net_id=g_timeout_add(1500,net_settled,NULL); }

/* ---- once in a session, not when the panel starts again */
static gboolean login_sound(gpointer d){ (void)d; sound("login","snd_login"); return FALSE; }
static double slept(void){ struct timespec a,b; clock_gettime(CLOCK_BOOTTIME,&a); clock_gettime(CLOCK_MONOTONIC,&b); return a.tv_sec-b.tv_sec+(a.tv_nsec-b.tv_nsec)/1e9; }
static gboolean sleep_check(gpointer d){ (void)d; static double was=-1; double n=slept(); if(was>=0&&n-was>1) hush=g_get_monotonic_time()+6000000; was=n; return TRUE; }
static void sounds_start(void){ sleep_check(NULL); g_timeout_add_seconds(2,sleep_check,NULL); usb_scan(); net_sound();
  int s=socket(AF_NETLINK,SOCK_DGRAM|SOCK_CLOEXEC|SOCK_NONBLOCK,NETLINK_KOBJECT_UEVENT); struct sockaddr_nl a={.nl_family=AF_NETLINK,.nl_groups=1}; if(s>=0){ if(bind(s,(struct sockaddr*)&a,sizeof a)==0) g_unix_fd_add(s,G_IO_IN,uevents,NULL); else close(s); }
  GVolumeMonitor *v=g_volume_monitor_get(); g_signal_connect(v,"mount-removed",G_CALLBACK(unmounted),NULL);
  const char *id=g_getenv("XDG_SESSION_ID"); char *n=g_strdup_printf("devz-login-%s",id?id:"0"),*f=g_build_filename(g_get_user_runtime_dir(),n,NULL); if(!g_file_test(f,G_FILE_TEST_EXISTS)){ g_file_set_contents(f,"",0,NULL); g_timeout_add(1200,login_sound,NULL);} g_free(n); g_free(f); }
