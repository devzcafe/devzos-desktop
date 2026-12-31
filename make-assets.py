#!/usr/bin/python3
# Draws the devzOS icons, wallpapers and window theme into ./assets. All shapes are our own.
import os,re,gi
gi.require_version('GdkPixbuf','2.0'); from gi.repository import GdkPixbuf
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets'))
BLUE,ORANGE,SEA,SLATE,TEAL,VIOLET,RED,GREEN,GOLD,ROSE,GREY='#2f6fed','#c2542d','#1c6fb8','#44526f','#0f8a83','#7463d8','#c0412f','#2c8a55','#b5791c','#a8456b','#5b6885'
G=dict(
 folder='<path d="M3 6.5A1.5 1.5 0 0 1 4.5 5h4.2l2.3 2.6h8.5A1.5 1.5 0 0 1 21 9.1v8.4a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5z"/>',
 globe='<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c5 5.4 5 12.600 0 18M12 3c-5 5.400-5 12.600 0 18"/>',
 code='<path d="M7.500 7 2.500 12l5 5M16.500 7l5 5-5 5M14 4.500l-4 15"/>',
 terminal='<path d="M5 6.500 10.500 12 5 17.500M13 18h7"/>',
 server='<rect x="3" y="4.500" width="18" height="6" rx="1"/><rect x="3" y="13.500" width="18" height="6" rx="1"/><path d="M7 7.500h.1M11 7.500h6M7 16.500h.1M11 16.500h6"/>',
 db='<ellipse cx="12" cy="6" rx="8" ry="3"/><path d="M4 6v12c0 1.700 3.600 3 8 3s8-1.300 8-3V6M4 12c0 1.700 3.600 3 8 3s8-1.300 8-3"/>',
 git='<circle cx="7" cy="5.500" r="2.200"/><circle cx="7" cy="18.500" r="2.200"/><circle cx="17.500" cy="8" r="2.200"/><path d="M7 7.700v8.600M17.500 10.200c0 4-10.500 2.500-10.500 6"/>',
 grid='<rect x="4" y="4" width="6.500" height="6.500"/><rect x="13.500" y="4" width="6.500" height="6.500"/><rect x="4" y="13.500" width="6.500" height="6.500"/><rect x="13.500" y="13.500" width="6.500" height="6.500"/>',
 chip='<rect x="6.500" y="6.500" width="11" height="11" rx="1"/><path d="M9.500 6.500V3M14.500 6.500V3M9.500 21v-3.500M14.500 21v-3.500M6.500 9.500H3M6.500 14.500H3M21 9.500h-3.500M21 14.500h-3.500"/>',
 doc='<path d="M6 3h8l4.500 4.500V21H6zM9 12h6.500M9 15h6.500M9 18h4"/>',
 camera='<path d="M3.500 8h4L9 5.500h6L16.500 8h4v11h-17z"/><circle cx="12" cy="13" r="3.200"/>',
 calc='<rect x="5" y="3" width="14" height="18" rx="1"/><path d="M8.500 7h7M9 12h.1M12 12h.1M15 12h.1M9 16.500h.1M12 16.500h.1M15 16.500h.1"/>',
 photo='<rect x="3.500" y="4.500" width="17" height="15"/><path d="m4 17 5-5 4 4 3-3 4.500 4M16 8.500h.1"/>',
 music='<circle cx="7" cy="18" r="2.500"/><circle cx="17" cy="16" r="2.500"/><path d="M9.500 18V6l10-2.500V16"/>',
 pdf='<path d="M6 3h8l4.500 4.500V21H6zM9.500 11h5.500M9.500 14.500h5.500"/>',
 box='<path d="M3.500 4.500h17v4.500h-17zM5 9v10.500h14V9M10 13h4"/>',
 home='<path d="M4 11 12 4l8 7v9H4zM10 20v-6h4v6"/>',
 eye='<path d="M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12z"/><circle cx="12" cy="12" r="2.800"/>',
 prev='<path d="M15 5.500 8.500 12l6.500 6.500"/>',next='<path d="M9 5.500 15.500 12 9 18.500"/>',up='<path d="M5.500 15 12 8.500l6.500 6.500"/>',down='<path d="M5.500 9 12 15.500 18.500 9"/>',pause='<path d="M8.500 5.500v13M15.500 5.500v13"/>',
 trash='<path d="M4 6.500h16M9 6.500V4h6v2.500M6 6.500 7 20.500h10l1-14M10 10.500v6M14 10.500v6"/>',
 sliders='<path d="M3 8h10M17 8h4M3 16h3M10 16h11"/><circle cx="15" cy="8" r="2"/><circle cx="8" cy="16" r="2"/>',
 download='<path d="M12 4v11M7 10.500l5 5 5-5M4.500 20h15"/>', search='<circle cx="11" cy="11" r="7"/><path d="m16.500 16.500 4.500 4.500"/>',
 lock='<rect x="5.500" y="11" width="13" height="9.500"/><path d="M8.500 11V7.500a3.500 3.500 0 0 1 7 0V11"/>',
 user='<circle cx="12" cy="8" r="4"/><path d="M4.500 20.500c0-8 15-8 15 0"/>', restart='<path d="M19.500 12a7.500 7.500 0 1 1-2.200-5.300L20 9M20 4v5h-5"/>',
 power='<path d="M12 3v9M7 6.500a7.500 7.500 0 1 0 10 0"/>', moon='<path d="M20 14.500A8.500 8.500 0 1 1 9.500 4a7 7 0 0 0 10.500 10.500z"/>',
 sun='<circle cx="12" cy="12" r="4"/><path d="M12 2.500v2M12 19.500v2M2.500 12h2M19.500 12h2M5.300 5.300l1.400 1.400M17.300 17.300l1.400 1.400M5.300 18.700l1.400-1.400M17.300 6.700l1.400-1.400"/>',
 bluetooth='<path d="m7 7.500 10 9-5 4.500V3l5 4.500-10 9"/>', app='<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M4 9h16"/>',
 volume='<path d="M4 9.500h3.500L12 5.500v13l-4.500-4H4zM15.500 9a4.500 4.500 0 0 1 0 6M18.500 6.500a8 8 0 0 1 0 11"/>', mute='<path d="M4 9.500h3.500L12 5.500v13l-4.500-4H4zM16 9.500l5 5M21 9.500l-5 5"/>',
 wifi='<path d="M2.500 9.500a14 14 0 0 1 19 0M5.800 13a9 9 0 0 1 12.400 0M9 16.300a4.500 4.500 0 0 1 6 0M12 19.500h.1"/>',
 wifi1='<path d="M9 16.300a4.500 4.500 0 0 1 6 0M12 19.500h.1"/><path opacity=".3" d="M2.500 9.500a14 14 0 0 1 19 0M5.800 13a9 9 0 0 1 12.400 0"/>',
 nowifi='<path opacity=".35" d="M2.500 9.500a14 14 0 0 1 19 0M5.800 13a9 9 0 0 1 12.400 0M9 16.300a4.500 4.500 0 0 1 6 0"/><path d="M4 4l16 16"/>', cable='<path d="M8 3v5M16 3v5M5.500 8h13v4a6.500 6.500 0 0 1-13 0zM12 18.500V22"/>',
 logout='<path d="M10 4H5v16h5M9.500 12H20M16 8l4 4-4 4"/>')
G.update(
 display='<rect x="3" y="4.500" width="18" height="12.500" rx="1.500"/><path d="M9 20.500h6M12 17v3.500"/>', brush='<path d="M20 4c-5 2-9 6-11 10l2.500 2.500C15.500 14 19 9.500 20 4zM8.500 14.500c-2.500 0-3 2-3.200 3.500-.2 1-1 1.500-1.800 1.700 4 1.300 7.500 0 7.500-2.700"/>',
 dock='<rect x="3" y="4.500" width="18" height="15" rx="1.500"/><path d="M3 15.500h18M6.500 17.500h.1M9.500 17.500h.1"/>', bell='<path d="M6 16.500V11a6 6 0 0 1 12 0v5.500l1.500 1.500h-15zM10 20.500h4"/>',
 keyboard='<rect x="2.500" y="6" width="19" height="12" rx="1.500"/><path d="M6 9.500h.1M9 9.500h.1M12 9.500h.1M15 9.500h.1M18 9.500h.1M6 12.500h.1M18 12.500h.1M9 15h6"/>', mouse='<rect x="7" y="3" width="10" height="18" rx="5"/><path d="M12 7v3"/>',
 clock='<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.500 2"/>', star='<path d="m12 3.500 2.600 5.500 6 .8-4.400 4.200 1.100 6-5.300-2.900L6.700 20l1.100-6-4.400-4.200 6-.8z"/>', play='<path d="M7 4.500 19 12 7 19.500z"/>', stop='<rect x="6" y="6" width="12" height="12" rx="1.500"/>',
 disk='<path d="M5.500 5h13l2.500 9v5H3v-5zM3 14h18M17 16.500h.1"/>', printer='<path d="M7 8.500V3.500h10v5M7 16.500H3.500v-8h17v8H17M7 13.500h10v7H7z"/>', refresh='<path d="M4.500 10a8 8 0 0 1 14-3L20.500 9M20.500 4v5h-5M19.500 14a8 8 0 0 1-14 3l-2-2M3.500 20v-5h5"/>',
 shield='<path d="M12 3l8 3v5.500c0 5-3.500 8-8 9.500-4.500-1.500-8-4.500-8-9.500V6zM8.500 12l2.500 2.500 4.500-5"/>', info='<circle cx="12" cy="12" r="9"/><path d="M12 11v5.500M12 7.500h.1"/>', plus='<path d="M12 5v14M5 12h14"/>', check='<path d="m5 12.500 4.500 4.500L19 7.500"/>', close='<path d="M6 6l12 12M18 6 6 18"/>',
 mic='<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.500 11a6.500 6.500 0 0 0 13 0M12 17.500V21M8.500 21h7"/>', micoff='<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.500 11a6.500 6.500 0 0 0 13 0M12 17.500V21M8.500 21h7M4 3.500l16 17"/>',
 usb='<path d="M8 10V3.500h8V10M6 10h12v10.500H6zM10.500 6.500h.1M13.500 6.500h.1"/>', headphones='<path d="M4 17v-4a8 8 0 0 1 16 0v4M4 14.500h3.500v6H4zM16.500 14.500H20v6h-3.500z"/>', phone='<rect x="7" y="2.500" width="10" height="19" rx="2"/><path d="M11 18.500h2"/>', edit='<path d="M4 20l1-4.500L16.500 4 20 7.500 8.500 19z"/>', copy='<rect x="8.500" y="8.500" width="12" height="12" rx="1.500"/><path d="M15.500 8.500v-5h-12v12h5"/>',
 mail='<rect x="3" y="5.500" width="18" height="13" rx="1.500"/><path d="m3.500 7 8.500 6 8.500-6"/>',
 square='<rect x="4" y="5" width="16" height="14" rx="1"/>', circle='<circle cx="12" cy="12" r="8"/>', arrow='<path d="M5 19 19 5M9.500 5H19v9.500"/>', line='<path d="M5 19 19 5"/>', text='<path d="M5 8V5h14v3M12 5v14M9 19h6"/>', arrowup='<path d="M12 19.500V5M5.500 11 12 4.500l6.500 6.500"/>', list='<path d="M9 6.500h11M9 12h11M9 17.500h11M4.500 6.500h.1M4.500 12h.1M4.500 17.500h.1"/>', menu='<path d="M4 6.500h16M4 12h16M4 17.500h16"/>', minus='<path d="M6 12h12"/>', panel='<rect x="3" y="4.500" width="18" height="15" rx="1.500"/><path d="M14.500 4.500v15"/>', link='<path d="M10 14a4 4 0 0 0 5.700 0l3.100-3.100a4 4 0 0 0-5.700-5.700L12 6.300M14 10a4 4 0 0 0-5.700 0l-3.100 3.100a4 4 0 0 0 5.700 5.700L12 17.700"/>', users='<circle cx="9" cy="8" r="3.500"/><path d="M3 20c0-3.500 2.500-6 6-6s6 2.500 6 6M15.500 4.800a3.500 3.500 0 0 1 0 6.400M17.500 14.300c2.200.8 3.500 2.900 3.500 5.700"/>', layout='<rect x="3.500" y="4" width="17" height="5.500" rx="1"/><rect x="3.500" y="13" width="7" height="7" rx="1"/><rect x="14" y="13" width="6.500" height="7" rx="1"/>', briefcase='<rect x="3" y="7.500" width="18" height="12" rx="1.500"/><path d="M8.500 7.500v-3h7v3M3 12.500h18M12 11.500v2"/>', undo='<path d="M8.500 5 4 9.500 8.500 14M4 9.500h10.500a5 5 0 0 1 0 10H9"/>',
 key='<circle cx="8" cy="15.500" r="4.500"/><path d="M11.500 12.500 20 4M16.500 7.500l3 3"/>', layers='<path d="m12 3.500 9 5-9 5-9-5zM3.500 13l8.500 4.500 8.500-4.500M3.500 17l8.500 4 8.500-4"/>', film='<rect x="3" y="5" width="18" height="14" rx="1.500"/><path d="M8 5v14M16 5v14M3 12h18"/>', folderopen='<path d="M3 18.500V5h6l2.300 2.500H19V11M3 18.500 6 11h16l-3 7.500z"/>', open='<path d="M10 5H4.500v14.500H19V14M13.500 4H20v6.500M20 4l-9 9"/>')
for i in range(5): G[f'bat{i}']='<rect x="2.500" y="7.500" width="16.500" height="9" rx="1.500"/><path d="M21.700 11v2"/>'+''.join(f'<path d="M{6+x*3.100:.1f} 10.500v3"/>' for x in range(i))
G['charge']='<rect x="2.500" y="7.500" width="16.500" height="9" rx="1.500"/><path d="M21.700 11v2M11.500 8.500 9 12.200h3.500L10 15.700"/>'
def glyph(n,c='#fff',w=1.7): return f'<g fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{G[n]}</g>'
def put(p,t): os.makedirs(os.path.dirname(p) or '.',exist_ok=True); open(p,'w').write(t)
def png(svg,p,w,h):
    l=GdkPixbuf.PixbufLoader.new_with_type('svg'); l.set_size(w,h); l.write(svg.encode()); l.close(); os.makedirs(os.path.dirname(p) or '.',exist_ok=True); l.get_pixbuf().savev(p,'png',[],[])
for n in G: put(f'glyphs/{n}.svg',f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">{glyph(n,"#dfe6f3")}</svg>')
LOGO='<path d="M14 12 34 32 14 52" stroke="{a}" stroke-width="9"/><path d="M36 53h15" stroke="{b}" stroke-width="9"/>'
logo=lambda a='#5b9bff',b='#5b9bff':f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><g fill="none" stroke-linecap="round" stroke-linejoin="round">{LOGO.format(a=a,b=b)}</g></svg>'
for n in G: put(f'glyphs-light/{n}.svg',f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">{glyph(n,"#33405a")}</svg>')
put('glyphs/logo.svg',logo()); put('glyphs-light/logo.svg',logo('#2f6fed','#2f6fed'))
A={ # icon name(s) -> glyph, colour
 'system-file-manager folder-manager pcmanfm devzos-files':('folder',BLUE),'web-browser firefox-esr firefox google-chrome chromium':('globe',ORANGE),'vscode code com.visualstudio.code':('code',SEA),
 'utilities-terminal lxterminal terminal devzos-terminal':('terminal',SLATE),'devzos-devcenter':('server',TEAL),'phpmyadmin':('db',VIOLET),'git devzos-git':('git',RED),'system-software-install devzos-software':('grid',GREEN),
 'utilities-system-monitor devzos-monitor':('chip',TEAL),'accessories-text-editor org.xfce.mousepad mousepad':('doc',SEA),'applets-screenshooter camera-photo devzos-screenshot':('camera',ROSE),'accessories-calculator galculator devzos-calc':('calc',GREY),
 'org.xfce.ristretto ristretto image-viewer devzos-photos':('photo',GOLD),'mpv multimedia-player devzos-media':('music',ROSE),'org.gnome.Evince evince document-viewer atril':('pdf',RED),'file-roller org.gnome.FileRoller package-x-generic':('box',GOLD),
 'preferences-system devzos-settings':('sliders',GREY),'devzos-welcome':('star',BLUE),'devzos-installer':('download',BLUE),'user-home':('home',BLUE),'user-trash user-trash-full':('trash',GREY),'application-x-executable':('app',SLATE)}
for names,(g,c) in A.items():
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><rect width="64" height="64" rx="15" fill="{c}"/><g transform="translate(15.500 15.500) scale(1.375)">{glyph(g)}</g></svg>'
    for n in names.split(): put(f'icons/devzOS/apps/{n}.svg',s)
def fold(g,c): return f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><rect x="4" y="4" width="56" height="56" rx="13" fill="{c}"/><g transform="translate(17 17) scale(1.250)">{glyph(g)}</g></svg>'
for names,g,c in (('folder inode-directory folder-publicshare folder-templates','folder',BLUE),('user-desktop','app',BLUE),('folder-documents','doc',SEA),('folder-download','download',GREEN),('folder-music','music',ROSE),('folder-pictures','photo',GOLD),('folder-videos','camera',RED),('folder-code','code',GOLD)):
    for n in names.split(): put(f'icons/devzOS/places/{n}.svg',fold(g,c))
for n in('user-home','user-trash','user-trash-full'): put(f'icons/devzOS/places/{n}.svg',open(f'icons/devzOS/apps/{n}.svg').read()); os.remove(f'icons/devzOS/apps/{n}.svg')
put('icons/devzOS/index.theme','[Icon Theme]\nName=devzOS\nInherits=Adwaita,hicolor\nDirectories=apps,places\n'+''.join(f'\n[{d}]\nSize=64\nMinSize=16\nMaxSize=512\nType=Scalable\nContext={c}\n' for d,c in(('apps','Applications'),('places','Places'))))
def wall(dark,col=None):
    bg,far,a0,a1,b0,b1,hi='#0e1422','#16213a','#31528d','#1f3a72','#5b9bff','#2a55ad','#4f8de8'
    if not dark: bg,far,a0,a1,b0,b1,hi='#dde7f7','#bcd0f1','#9dbdf5','#8fb0ea','#62a0ff','#3866c4','#62a0ff'
    if col: bg,far,a0,a1,b0,b1,hi=col
    c=lambda x,y,d,w,s,o=1:f'<path d="M{x-d} {y-d*1.040}L{x} {y}L{x-d} {y+d*1.040}" stroke="{s}" stroke-width="{w}" opacity="{o}"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="810" viewBox="0 45 1440 810"><defs><linearGradient id="a" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a0}"/><stop offset="1" stop-color="{a1}"/></linearGradient><linearGradient id="b" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="{b0}"/><stop offset="1" stop-color="{b1}"/></linearGradient></defs><rect y="0" width="1440" height="900" fill="{bg}"/><g fill="none" stroke-linejoin="round" stroke-linecap="round">{c(690,426,700,130,far,.45)}{c(745,426,700,60,far,.8)}{c(925,426,700,110,far,1)}{c(900,426,700,72,a1,.55)}{c(912,426,265,66,"url(#a)",.8)}{c(866,426,130,34,"url(#b)")}<path d="M910 562h120" stroke="{hi}" stroke-width="34"/></g></svg>'''
for d,n in((1,'dark'),(0,'light')): png(wall(d),f'devzos-{n}.png',1920,1080)
for n,col in dict(green=('#0c1a18','#123029','#25695a','#1a4d41','#3ccfa8','#1f8a6d','#35bf99'),purple=('#171022','#271b3b','#5b3d8c','#432c6b','#b88cff','#6f48b8','#a67be8'),orange=('#1d130c','#352216','#8a4f28','#653818','#f49a57','#b05c22','#e88b48')).items(): png(wall(1,col),f'devzos-{n}.png',1920,1080)
def thumb(bg,a): return f'<svg xmlns="http://www.w3.org/2000/svg" width="270" height="152" viewBox="0 0 270 152"><rect width="270" height="152" rx="12" fill="{bg}"/><path d="M22 0h52l62 60q10 14 0 28L74 152H22l74-76z" fill="{a}"/><rect x="152" y="104" width="68" height="20" rx="10" fill="{a}"/></svg>'
for n,bg,a in(('dark','#17305f','#5b9bff'),('light','#d6e4fa','#3f7fea'),('sun','#1b2130','#aab4c9'),('green','#123a35','#3ccfa8'),('purple','#3b2147','#b88cff'),('orange','#4a2a1c','#f49a57')): png(thumb(bg,a),f'thumbs/{n}.png',270,152)
# window theme for IceWM
# IceWM wants the normal picture above the pressed one, so each file is two title bars high
def tb(g,bg,fg,bg2,fg2):
    one=lambda y,a,f:f'<g transform="translate(0 {y})"><circle cx="16" cy="18" r="11" fill="{a}"/><g fill="none" stroke="{f}" stroke-width="1.500" stroke-linecap="round" stroke-linejoin="round">{g}</g></g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="72" viewBox="0 0 32 72"><rect width="32" height="72" fill="{BAR}"/>{one(0,bg,fg)}{one(36,bg2,fg2)}</svg>'
W={'minimize':'<path d="m12.500 16.500 3.500 3.500 3.500-3.500"/>','maximize':'<rect x="12" y="14" width="8" height="8" rx="1"/>','restore':'<path d="M14.500 14v-1.500h6v6H19"/><rect x="11.500" y="14.500" width="7" height="7" rx="1"/>','close':'<path d="m12.500 14.500 7 7M19.500 14.500l-7 7"/>'}
THEME='''ThemeAuthor="devzOS"
ThemeDescription="devzOS"
Look=flat
BorderSizeX=1
BorderSizeY=1
DlgBorderSizeX=1
DlgBorderSizeY=1
CornerSizeX=24
CornerSizeY=24
TitleBarHeight=36
TitleBarJustify=0
TitleBarHorzOffset=6
TitleButtonsLeft="s"
TitleButtonsRight="xmi"
TitleButtonsSupported="xmis"
RolloverButtonsSupported=1
ShowMenuButtonIcon=1
MenuIconSize=18
TitleFontNameXft="Figtree:size=10:weight=180"
MenuFontNameXft="Figtree:size=10"
ToolTipFontNameXft="Figtree:size=10"
QuickSwitchFontNameXft="Figtree:size=11"
ColorActiveBorder="rgb:5a/6c/96"
ColorNormalBorder="rgb:3a/45/60"
ColorActiveTitleBar="rgb:16/1b/28"
ColorNormalTitleBar="rgb:16/1b/28"
ColorActiveTitleBarText="rgb:DF/E6/F3"
ColorNormalTitleBarText="rgb:8A/94/AA"
ColorActiveTitleButton="rgb:16/1b/28"
ColorNormalTitleButton="rgb:16/1b/28"
ColorNormalMenu="rgb:18/1e/2c"
ColorNormalMenuItemText="rgb:DF/E6/F3"
ColorActiveMenuItem="rgb:2a/42/75"
ColorActiveMenuItemText="rgb:FF/FF/FF"
ColorDisabledMenuItemText="rgb:5B/68/85"
ColorDialog="rgb:1b/21/30"
ColorLabel="rgb:1b/21/30"
ColorLabelText="rgb:DF/E6/F3"
ColorNormalButton="rgb:2f/38/4d"
ColorNormalButtonText="rgb:DF/E6/F3"
ColorActiveButton="rgb:2f/6f/ed"
ColorActiveButtonText="rgb:FF/FF/FF"
ColorInput="rgb:16/1b/28"
ColorInputText="rgb:DF/E6/F3"
ColorToolTip="rgb:23/2a/3b"
ColorToolTipText="rgb:DF/E6/F3"
ColorQuickSwitch="rgb:18/1e/2c"
ColorQuickSwitchText="rgb:DF/E6/F3"
ColorQuickSwitchActive="rgb:2a/42/75"
ColorMoveSizeStatus="rgb:18/1e/2c"
ColorMoveSizeStatusText="rgb:DF/E6/F3"
DesktopBackgroundColor="rgb:0e/14/22"
'''
def icewm(d,m):
    global BAR; BAR=m('#161b28')
    for n,g in W.items():
        hot='#c0412f' if n=='close' else m('#3d4966'); hf='#ffffff' if n=='close' else m('#ffffff')
        png(tb(g,m('#2f384d'),m('#dfe6f3'),hot,hf),f'{d}/{n}A.png',32,72); png(tb(g,m('#232a3b'),m('#8a94aa'),hot,hf),f'{d}/{n}I.png',32,72); png(tb(g,hot,hf,m('#2a4275'),m('#ffffff')),f'{d}/{n}O.png',32,72)
    put(f'{d}/default.theme',re.sub(r'rgb:(\w\w)/(\w\w)/(\w\w)',lambda x:'rgb:'+'/'.join(re.findall('..',m('#'+''.join(x.groups()).lower())[1:])),THEME))
LIGHT={'#161b28':'#eef2fa','#3d4966':'#c3cfe3','#ffffff':'#1a2233','#2f384d':'#dde5f2','#dfe6f3':'#1a2233','#232a3b':'#e6ecf6','#8a94aa':'#6b778f','#2a4275':'#cfdefb','#2c3448':'#c6d1e4','#5a6c96':'#8296bb','#3a4560':'#c6d1e4','#181e2c':'#f7f9fd','#5b6885':'#9aa5bb','#1b2130':'#ffffff','#0e1422':'#dde7f7'}
icewm('icewm',lambda c:c); icewm('icewm-light',lambda c:LIGHT.get(c,c))
