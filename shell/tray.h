/* The system tray: icons of programs that keep running in the background, by the StatusNotifierItem protocol.
   devz-shell is both the watcher, where programs report their icon, and the host, which shows it. Menus come over com.canonical.dbusmenu.
   Included by devz-shell.c only. */
#define SNI_W "org.kde.StatusNotifierWatcher"
#define SNI_I "org.kde.StatusNotifierItem"
#define DBM "com.canonical.dbusmenu"
#define PX 20
enum { SNI_WAIT=3000 }; /* ms a program gets to answer */
typedef struct { char *key,*bus,*path,*menu; GtkWidget *btn,*img,*pop; GCancellable *stop; GdkEvent *ev; guint sub,watch,later; gboolean only_menu; } Sni;
typedef struct { GtkWidget *menu; char *bus,*path; int id; } Fill;
static GtkWidget *traybox; static GList *snis; static GDBusConnection *sbus; static GHashTable *icon_dirs;

/* ---- menus */
static void dbm_fill(GtkWidget *menu,const char *bus,const char *path,GVariant *kids);
static void dbm_event(const char *bus,const char *path,int id,const char *what){ g_dbus_connection_call(sbus,bus,path,DBM,"Event",g_variant_new("(isvu)",id,what,g_variant_new_int32(0),(guint32)gtk_get_current_event_time()),NULL,G_DBUS_CALL_FLAGS_NONE,SNI_WAIT,NULL,NULL,NULL); }
static void dbm_click(GtkWidget *i,gpointer d){ (void)d; if(gtk_menu_item_get_submenu(GTK_MENU_ITEM(i))) return; dbm_event(g_object_get_data(G_OBJECT(i),"bus"),g_object_get_data(G_OBJECT(i),"path"),GPOINTER_TO_INT(g_object_get_data(G_OBJECT(i),"id")),"clicked"); }
static void fill_free(Fill *f){ g_object_unref(f->menu); g_free(f->bus); g_free(f->path); g_free(f); }
static void dbm_sub_got(GObject *o,GAsyncResult *r,gpointer d){ Fill *f=d; GVariant *v=g_dbus_connection_call_finish(G_DBUS_CONNECTION(o),r,NULL);
  if(v){ GVariant *k=NULL; g_variant_get(v,"(u(ia{sv}@av))",NULL,NULL,NULL,&k); if(g_variant_n_children(k)&&gtk_menu_get_attach_widget(GTK_MENU(f->menu))){ clear(f->menu); dbm_fill(f->menu,f->bus,f->path,k); gtk_menu_reposition(GTK_MENU(f->menu)); } g_variant_unref(k); g_variant_unref(v); } fill_free(f); }
static void dbm_layout(const char *bus,const char *path,int id,GCancellable *c,GAsyncReadyCallback cb,gpointer d){ g_dbus_connection_call(sbus,bus,path,DBM,"GetLayout",g_variant_new("(iias)",id,-1,NULL),G_VARIANT_TYPE("(u(ia{sv}av))"),G_DBUS_CALL_FLAGS_NONE,SNI_WAIT,c,cb,d); }
static void dbm_sub_ready(GObject *o,GAsyncResult *r,gpointer d){ Fill *f=d; gboolean fresh=FALSE; GVariant *v=g_dbus_connection_call_finish(G_DBUS_CONNECTION(o),r,NULL); if(v){ g_variant_get(v,"(b)",&fresh); g_variant_unref(v); }
  if(fresh) dbm_layout(f->bus,f->path,f->id,NULL,dbm_sub_got,f); else fill_free(f); }
/* some programs make a submenu only when it is about to open */
static void dbm_sub_show(GtkWidget *m,GtkWidget *i){ Fill *f=g_new0(Fill,1); f->menu=g_object_ref(m); f->bus=g_strdup(g_object_get_data(G_OBJECT(i),"bus")); f->path=g_strdup(g_object_get_data(G_OBJECT(i),"path")); f->id=GPOINTER_TO_INT(g_object_get_data(G_OBJECT(i),"id"));
  g_dbus_connection_call(sbus,f->bus,f->path,DBM,"AboutToShow",g_variant_new("(i)",f->id),G_VARIANT_TYPE("(b)"),G_DBUS_CALL_FLAGS_NONE,SNI_WAIT,NULL,dbm_sub_ready,f); }
static void dbm_fill(GtkWidget *menu,const char *bus,const char *path,GVariant *kids){ GVariantIter it; GVariant *box; g_variant_iter_init(&it,kids);
  while((box=g_variant_iter_next_value(&it))){ GVariant *n=g_variant_get_variant(box); g_variant_unref(box); if(!g_variant_is_of_type(n,G_VARIANT_TYPE("(ia{sv}av)"))){ g_variant_unref(n); continue; }
    int id; GVariant *pr,*sub; g_variant_get(n,"(i@a{sv}@av)",&id,&pr,&sub); g_variant_unref(n); const char *type="",*label="",*tog="",*ch="",*ic=""; gboolean on=TRUE,vis=TRUE; int st=0;
    g_variant_lookup(pr,"type","&s",&type); g_variant_lookup(pr,"label","&s",&label); g_variant_lookup(pr,"toggle-type","&s",&tog); g_variant_lookup(pr,"children-display","&s",&ch); g_variant_lookup(pr,"icon-name","&s",&ic); g_variant_lookup(pr,"enabled","b",&on); g_variant_lookup(pr,"visible","b",&vis); g_variant_lookup(pr,"toggle-state","i",&st);
    if(vis){ GtkWidget *i; if(!strcmp(type,"separator")) i=gtk_separator_menu_item_new();
      else { if(*tog){ i=gtk_check_menu_item_new_with_mnemonic(label); gtk_check_menu_item_set_draw_as_radio(GTK_CHECK_MENU_ITEM(i),!strcmp(tog,"radio")); gtk_check_menu_item_set_active(GTK_CHECK_MENU_ITEM(i),st==1); gtk_check_menu_item_set_inconsistent(GTK_CHECK_MENU_ITEM(i),st!=0&&st!=1); }
        else i=gtk_menu_item_new_with_mnemonic(label);
        gtk_widget_set_sensitive(i,on); g_object_set_data_full(G_OBJECT(i),"bus",g_strdup(bus),g_free); g_object_set_data_full(G_OBJECT(i),"path",g_strdup(path),g_free); g_object_set_data(G_OBJECT(i),"id",GINT_TO_POINTER(id));
        if(!strcmp(ch,"submenu")||g_variant_n_children(sub)){ GtkWidget *m=gtk_menu_new(); dbm_fill(m,bus,path,sub); gtk_menu_item_set_submenu(GTK_MENU_ITEM(i),m); g_signal_connect(m,"show",G_CALLBACK(dbm_sub_show),i); }
        g_signal_connect(i,"activate",G_CALLBACK(dbm_click),NULL); }
      gtk_widget_show(i); gtk_menu_shell_append(GTK_MENU_SHELL(menu),i); }
    g_variant_unref(pr); g_variant_unref(sub); } }
static void sni_menu_got(GObject *o,GAsyncResult *r,gpointer d){ GError *e=NULL; GVariant *v=g_dbus_connection_call_finish(G_DBUS_CONNECTION(o),r,&e); if(!v){ if(!g_error_matches(e,G_IO_ERROR,G_IO_ERROR_CANCELLED)) g_warning("tray menu: %s",e->message); g_error_free(e); return; }
  Sni *s=d; GVariant *k; g_variant_get(v,"(u(ia{sv}@av))",NULL,NULL,NULL,&k); if(s->pop) gtk_widget_destroy(s->pop); s->pop=gtk_menu_new(); g_object_add_weak_pointer(G_OBJECT(s->pop),(gpointer*)&s->pop); gtk_menu_attach_to_widget(GTK_MENU(s->pop),s->btn,NULL); dbm_fill(s->pop,s->bus,s->menu,k); g_variant_unref(k); g_variant_unref(v);
  GList *l=gtk_container_get_children(GTK_CONTAINER(s->pop)); gboolean any=l!=NULL; g_list_free(l); if(any) gtk_menu_popup_at_widget(GTK_MENU(s->pop),s->btn,GDK_GRAVITY_NORTH_EAST,GDK_GRAVITY_SOUTH_EAST,s->ev); }
static void sni_menu_ready(GObject *o,GAsyncResult *r,gpointer d){ GError *e=NULL; GVariant *v=g_dbus_connection_call_finish(G_DBUS_CONNECTION(o),r,&e); gboolean gone=e&&g_error_matches(e,G_IO_ERROR,G_IO_ERROR_CANCELLED); if(v) g_variant_unref(v); g_clear_error(&e); if(gone) return; Sni *s=d; if(s->menu) dbm_layout(s->bus,s->menu,0,s->stop,sni_menu_got,s); }
static void sni_menu(Sni *s){ dbm_event(s->bus,s->menu,0,"opened"); g_dbus_connection_call(sbus,s->bus,s->menu,DBM,"AboutToShow",g_variant_new("(i)",0),NULL,G_DBUS_CALL_FLAGS_NONE,SNI_WAIT,s->stop,sni_menu_ready,s); }

/* ---- the icon */
static GdkPixbuf *sni_file(const char *f){ return g_file_test(f,G_FILE_TEST_IS_REGULAR)?gdk_pixbuf_new_from_file_at_size(f,PX,PX,NULL):NULL; }
static GdkPixbuf *sni_named(Sni *s,const char *n,const char *dir){ if(!n||!*n) return NULL; if(*n=='/') return sni_file(n); GdkPixbuf *p=NULL; GtkIconTheme *t=gtk_icon_theme_get_default();
  if(dir&&*dir=='/'){ const char *x[]={"svg","png"}; for(int i=0;i<2&&!p;i++){ char *f=g_strdup_printf("%s/%s.%s",dir,n,x[i]); p=sni_file(f); g_free(f); } if(p) return p; if(g_hash_table_add(icon_dirs,g_strdup(dir))) gtk_icon_theme_append_search_path(t,dir); }
  GtkIconInfo *i=gtk_icon_theme_lookup_icon(t,n,PX,GTK_ICON_LOOKUP_FORCE_SIZE); if(i){ p=gtk_icon_info_load_symbolic_for_context(i,gtk_widget_get_style_context(s->btn),NULL,NULL); g_object_unref(i); } return p; }
/* pictures sent as they are: ARGB, the alpha byte first. The smallest that is large enough, else the largest */
static GdkPixbuf *sni_pixels(GVariant *v){ if(!v||!g_variant_is_of_type(v,G_VARIANT_TYPE("a(iiay)"))) return NULL; GVariant *best=NULL; int bw=0,bh=0;
  for(gsize i=0;i<g_variant_n_children(v);i++){ int w,h; GVariant *b; g_variant_get_child(v,i,"(ii@ay)",&w,&h,&b); gboolean ok=w>0&&h>0&&w<=1024&&h<=1024&&g_variant_get_size(b)==(gsize)w*h*4; if(ok&&(!best||(bh<PX?h>bh:h>=PX&&h<bh))){ if(best) g_variant_unref(best); best=b; bw=w; bh=h; } else g_variant_unref(b); }
  if(!best) return NULL; const guchar *a=g_variant_get_data(best); gsize n=(gsize)bw*bh; guchar *o=g_malloc(n*4); for(gsize i=0;i<n;i++){ o[i*4]=a[i*4+1]; o[i*4+1]=a[i*4+2]; o[i*4+2]=a[i*4+3]; o[i*4+3]=a[i*4]; } g_variant_unref(best);
  GBytes *y=g_bytes_new_take(o,n*4); GdkPixbuf *p=gdk_pixbuf_new_from_bytes(y,GDK_COLORSPACE_RGB,TRUE,8,bw,bh,bw*4); g_bytes_unref(y); double k=(double)PX/MAX(bw,bh); GdkPixbuf *r=gdk_pixbuf_scale_simple(p,MAX(1,(int)(bw*k+.5)),MAX(1,(int)(bh*k+.5)),GDK_INTERP_BILINEAR); g_object_unref(p); return r; }
static void sni_got(GObject *o,GAsyncResult *r,gpointer d){ GError *e=NULL; GVariant *v=g_dbus_connection_call_finish(G_DBUS_CONNECTION(o),r,&e); if(!v){ if(!g_error_matches(e,G_IO_ERROR,G_IO_ERROR_CANCELLED)) g_warning("tray icon: %s",e->message); g_error_free(e); return; }
  Sni *s=d; GVariant *p=g_variant_get_child_value(v,0); const char *st="Active",*ic="",*at="",*dir="",*ti="",*id="",*menu="",*tt=NULL,*tb=NULL; gboolean only=FALSE;
  g_variant_lookup(p,"Status","&s",&st); g_variant_lookup(p,"IconName","&s",&ic); g_variant_lookup(p,"AttentionIconName","&s",&at); g_variant_lookup(p,"IconThemePath","&s",&dir); g_variant_lookup(p,"Title","&s",&ti); g_variant_lookup(p,"Id","&s",&id); g_variant_lookup(p,"ItemIsMenu","b",&only); if(!g_variant_lookup(p,"Menu","&o",&menu)) g_variant_lookup(p,"Menu","&s",&menu);
  GVariant *tv=g_variant_lookup_value(p,"ToolTip",G_VARIANT_TYPE("(sa(iiay)ss)")); if(tv) g_variant_get(tv,"(&s@a(iiay)&s&s)",NULL,NULL,&tt,&tb);
  g_free(s->menu); s->menu=g_variant_is_object_path(menu)&&strcmp(menu,"/")&&strcmp(menu,"/NO_DBUSMENU")?g_strdup(menu):NULL; s->only_menu=only;
  GdkPixbuf *b=NULL; if(!strcmp(st,"NeedsAttention")){ b=sni_named(s,at,dir); if(!b){ GVariant *x=g_variant_lookup_value(p,"AttentionIconPixmap",NULL); b=sni_pixels(x); if(x) g_variant_unref(x); } }
  if(!b) b=sni_named(s,ic,dir); if(!b){ GVariant *x=g_variant_lookup_value(p,"IconPixmap",NULL); b=sni_pixels(x); if(x) g_variant_unref(x); } if(!b) b=sni_named(s,"application-x-executable",NULL);
  if(b){ gtk_image_set_from_pixbuf(GTK_IMAGE(s->img),b); g_object_unref(b); }
  const char *name=tt&&*tt?tt:*ti?ti:id; char *tip=tb&&*tb&&!strchr(tb,'<')?g_strdup_printf("%s\n%s",name,tb):g_strdup(name); gtk_widget_set_tooltip_text(s->btn,*tip?tip:NULL); g_free(tip);
  gtk_widget_set_visible(s->btn,strcmp(st,"Passive")!=0); if(tv) g_variant_unref(tv); g_variant_unref(p); g_variant_unref(v); }
static gboolean sni_read(gpointer d){ Sni *s=d; s->later=0; g_dbus_connection_call(sbus,s->bus,s->path,"org.freedesktop.DBus.Properties","GetAll",g_variant_new("(s)",SNI_I),G_VARIANT_TYPE("(a{sv})"),G_DBUS_CALL_FLAGS_NONE,SNI_WAIT,s->stop,sni_got,s); return FALSE; }
static void sni_signal(GDBusConnection *c,const char *from,const char *path,const char *i,const char *sig,GVariant *v,gpointer d){ (void)c;(void)from;(void)path;(void)i;(void)v; Sni *s=d; if(g_str_has_prefix(sig,"New")&&!s->later) s->later=g_timeout_add(60,sni_read,s); }

/* ---- clicks */
static void sni_active(GObject *o,GAsyncResult *r,gpointer d){ GError *e=NULL; GVariant *v=g_dbus_connection_call_finish(G_DBUS_CONNECTION(o),r,&e); if(v){ g_variant_unref(v); return; } gboolean no=g_error_matches(e,G_DBUS_ERROR,G_DBUS_ERROR_UNKNOWN_METHOD)||g_error_matches(e,G_DBUS_ERROR,G_DBUS_ERROR_UNKNOWN_INTERFACE)||g_error_matches(e,G_DBUS_ERROR,G_DBUS_ERROR_NOT_SUPPORTED); g_error_free(e); if(no){ Sni *s=d; if(s->menu) sni_menu(s); } }
static void sni_call(Sni *s,const char *m,GVariant *a,GAsyncReadyCallback cb){ g_dbus_connection_call(sbus,s->bus,s->path,SNI_I,m,a,NULL,G_DBUS_CALL_FLAGS_NONE,SNI_WAIT,cb?s->stop:NULL,cb,s); }
static gboolean sni_press(GtkWidget *w,GdkEventButton *e,Sni *s){ (void)w; if(e->type!=GDK_BUTTON_PRESS) return TRUE; if(s->ev) gdk_event_free(s->ev); s->ev=gdk_event_copy((GdkEvent*)e); int x=e->x_root,y=e->y_root;
  if(e->button==1){ if(s->only_menu&&s->menu) sni_menu(s); else sni_call(s,"Activate",g_variant_new("(ii)",x,y),sni_active); } else if(e->button==2) sni_call(s,"SecondaryActivate",g_variant_new("(ii)",x,y),NULL);
  else if(e->button==3){ if(s->menu) sni_menu(s); else sni_call(s,"ContextMenu",g_variant_new("(ii)",x,y),NULL); } return TRUE; }
static gboolean sni_scroll(GtkWidget *w,GdkEventScroll *e,Sni *s){ (void)w; int n=e->direction==GDK_SCROLL_UP?-120:e->direction==GDK_SCROLL_DOWN?120:0; if(n) sni_call(s,"Scroll",g_variant_new("(is)",n,"vertical"),NULL); return TRUE; }

/* ---- the watcher */
static void sni_tell(const char *sig,GVariant *a){ g_dbus_connection_emit_signal(sbus,NULL,"/StatusNotifierWatcher",SNI_W,sig,a,NULL); }
static void sni_drop(Sni *s){ snis=g_list_remove(snis,s); g_cancellable_cancel(s->stop); g_object_unref(s->stop); g_dbus_connection_signal_unsubscribe(sbus,s->sub); g_bus_unwatch_name(s->watch); if(s->later) g_source_remove(s->later); if(s->pop){ g_object_remove_weak_pointer(G_OBJECT(s->pop),(gpointer*)&s->pop); gtk_widget_destroy(s->pop); }
  gtk_widget_destroy(s->btn); sni_tell("StatusNotifierItemUnregistered",g_variant_new("(s)",s->key)); if(s->ev) gdk_event_free(s->ev); g_free(s->key); g_free(s->bus); g_free(s->path); g_free(s->menu); g_free(s); }
static void sni_gone(GDBusConnection *c,const char *n,gpointer d){ (void)c;(void)n; sni_drop(d); }
static void sni_add(const char *bus,const char *path){ char *key=g_strconcat(bus,path,NULL); for(GList *l=snis;l;l=l->next){ Sni *s=l->data; if(!strcmp(s->key,key)){ g_free(key); if(!s->later) s->later=g_timeout_add(60,sni_read,s); return; } }
  Sni *s=g_new0(Sni,1); s->key=key; s->bus=g_strdup(bus); s->path=g_strdup(path); s->stop=g_cancellable_new(); s->img=gtk_image_new(); s->btn=btn(s->img,"sni",NULL,NULL); gtk_widget_set_valign(s->btn,GTK_ALIGN_CENTER); gtk_widget_set_can_focus(s->btn,FALSE); gtk_widget_add_events(s->btn,GDK_SCROLL_MASK); gtk_widget_show(s->img);
  g_signal_connect(s->btn,"button-press-event",G_CALLBACK(sni_press),s); g_signal_connect(s->btn,"scroll-event",G_CALLBACK(sni_scroll),s); gtk_box_pack_start(GTK_BOX(traybox),s->btn,0,0,0); snis=g_list_append(snis,s);
  s->sub=g_dbus_connection_signal_subscribe(sbus,bus,SNI_I,NULL,path,NULL,G_DBUS_SIGNAL_FLAGS_NONE,sni_signal,s,NULL); s->watch=g_bus_watch_name_on_connection(sbus,bus,G_BUS_NAME_WATCHER_FLAGS_NONE,NULL,sni_gone,s,NULL); sni_read(s); sni_tell("StatusNotifierItemRegistered",g_variant_new("(s)",key)); }
static void snw_call(GDBusConnection *c,const char *from,const char *p,const char *i,const char *m,GVariant *a,GDBusMethodInvocation *q,gpointer d){ (void)c;(void)p;(void)i;(void)d;
  if(!strcmp(m,"RegisterStatusNotifierItem")){ const char *n; g_variant_get(a,"(&s)",&n); const char *sl=strchr(n,'/'); char *bus=sl==n?g_strdup(from):sl?g_strndup(n,sl-n):g_strdup(n); const char *path=sl?sl:"/StatusNotifierItem";
    if(!g_dbus_is_name(bus)||!g_variant_is_object_path(path)){ g_dbus_method_invocation_return_error(q,G_DBUS_ERROR,G_DBUS_ERROR_INVALID_ARGS,"Not a bus name or a path: %s",n); g_free(bus); return; } sni_add(bus,path); g_free(bus); }
  g_dbus_method_invocation_return_value(q,NULL); }
static GVariant *snw_prop(GDBusConnection *c,const char *from,const char *p,const char *i,const char *n,GError **e,gpointer d){ (void)c;(void)from;(void)p;(void)i;(void)e;(void)d; if(!strcmp(n,"IsStatusNotifierHostRegistered")) return g_variant_new_boolean(TRUE); if(!strcmp(n,"ProtocolVersion")) return g_variant_new_int32(0);
  GVariantBuilder b; g_variant_builder_init(&b,G_VARIANT_TYPE("as")); for(GList *l=snis;l;l=l->next) g_variant_builder_add(&b,"s",((Sni*)l->data)->key); return g_variant_builder_end(&b); }
static const char snw_xml[]="<node><interface name='" SNI_W "'><method name='RegisterStatusNotifierItem'><arg type='s' direction='in'/></method><method name='RegisterStatusNotifierHost'><arg type='s' direction='in'/></method>"
  "<property name='RegisteredStatusNotifierItems' type='as' access='read'/><property name='IsStatusNotifierHostRegistered' type='b' access='read'/><property name='ProtocolVersion' type='i' access='read'/>"
  "<signal name='StatusNotifierItemRegistered'><arg type='s'/></signal><signal name='StatusNotifierItemUnregistered'><arg type='s'/></signal><signal name='StatusNotifierHostRegistered'/></interface></node>";
static void snw_bus(GDBusConnection *c,const char *n,gpointer d){ (void)n;(void)d; static const GDBusInterfaceVTable vt={snw_call,snw_prop,NULL,{0}}; GError *e=NULL; sbus=g_object_ref(c); GDBusNodeInfo *i=g_dbus_node_info_new_for_xml(snw_xml,NULL); if(!g_dbus_connection_register_object(c,"/StatusNotifierWatcher",i->interfaces[0],&vt,NULL,NULL,&e)){ g_warning("tray: %s",e->message); g_error_free(e); } g_dbus_node_info_unref(i); }
static void snw_named(GDBusConnection *c,const char *n,gpointer d){ (void)c;(void)n;(void)d; sni_tell("StatusNotifierHostRegistered",NULL); }
static GtkWidget *tray_new(void){ traybox=gtk_box_new(0,0); icon_dirs=g_hash_table_new_full(g_str_hash,g_str_equal,g_free,NULL); g_bus_own_name(G_BUS_TYPE_SESSION,SNI_W,G_BUS_NAME_OWNER_FLAGS_NONE,snw_bus,snw_named,NULL,NULL,NULL); return traybox; }
