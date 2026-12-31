#!/usr/bin/python3
# Draws the pictures for the GRUB menus and the boot screen (design 501-505, 709)
import os,sys,importlib.util
here=os.path.dirname(os.path.abspath(__file__)); sp=importlib.util.spec_from_file_location('ma',os.path.join(here,'..','make-assets.py')); ma=importlib.util.module_from_spec(sp); sp.loader.exec_module(ma); os.chdir(here); png=ma.png
svg=lambda w,h,b:f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{b}</svg>'
mark='<g fill="none" stroke="#5b9bff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"><path d="M14 12 34 32 14 52M36 53h15"/></g>'
# Words are drawn as outlines: the picture is then the same everywhere, also where the SVG reader cannot see our fonts
import cairo; gi=ma.gi; gi.require_version('Pango','1.0'); gi.require_version('PangoCairo','1.0'); from gi.repository import Pango,PangoCairo
if 'Figtree' not in {x.get_name() for x in PangoCairo.FontMap.get_default().list_families()}: sys.exit('Figtree is not installed: install the package, or point FONTCONFIG_FILE to ./fonts')
def text(t,x,y,s,c,w=400,a='start',ls=0):
    k=cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8,8,8)); l=PangoCairo.create_layout(k); d=Pango.FontDescription('Figtree'); d.set_weight(w); d.set_absolute_size(s*20*Pango.SCALE); l.set_font_description(d); l.set_text(t,-1)
    if ls: q=Pango.AttrList(); q.insert(Pango.attr_letter_spacing_new(int(ls*20*Pango.SCALE))); l.set_attributes(q)
    k.move_to(0,-l.get_baseline()/Pango.SCALE); PangoCairo.layout_path(k,l); p=''.join('MLCZ'[o]+' '.join(f'{v/20:.2f}' for v in v_) for o,v_ in k.copy_path()); n=l.get_size()[0]/Pango.SCALE/20
    return f'<path fill="{c}" transform="translate({x-(n/2 if a=="middle" else n if a=="end" else 0):.2f} {y})" d="{p}"/>',n
def word(x,y,s,a='start'):
    ls=-s*.02; w1=text('devz',0,0,s,'',700,ls=ls)[1]; w2=text('OS',0,0,s,'',700,ls=ls)[1]; x-=(w1+w2)/2 if a=='middle' else 0; return text('devz',x,y,s,'#dfe6f3',700,ls=ls)[0]+text('OS',x+w1,y,s,'#7aaeff',700,ls=ls)[0]
txt=lambda t,w,h,s,c='#9aa5bb',wt=400:svg(w,h,text(t,w/2,h/2+s*.35,s,c,wt,'middle')[0])
# ---- GRUB: logo, picture behind, blue bar of the chosen line
png(svg(250,64,f'<g transform="translate(-2.600 4) scale(.957)">{mark}</g>'+word(70,50,52)),'grub/logo.png',250,64)
dim=ma.wall(1).replace('</svg>','<rect y="0" width="1440" height="900" fill="#0e1422" opacity=".86"/></svg>'); png(dim,'grub/background.png',1920,1080)
R=svg(44,52,'<rect width="44" height="52" rx="14" fill="#2a66de"/>'); png(R,'/tmp/sel.png',44,52)
from gi.repository import GdkPixbuf
p=GdkPixbuf.Pixbuf.new_from_file('/tmp/sel.png'); os.remove('/tmp/sel.png'); X=((0,14),(14,16),(30,14)); Y=((0,14),(14,24),(38,14))
for r,(y,h) in zip('nms',Y):
    for c,(x,w) in zip('wme',X):
        n={'mm':'c','nm':'n','sm':'s','mw':'w','me':'e'}.get(r+c,r+c); s=GdkPixbuf.Pixbuf.new(0,True,8,w,h); p.copy_area(x,y,w,h,s,0,0); s.savev(f'grub/sel_{n}.png','png',[],[])
# A line of the menu: GRUB can only show a picture and a title, so the picture is as wide as the line and carries the grey words at the right
def line(n,g,t=''): png(svg(532,24,f'<svg x="6" y="2" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#dfe6f3" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ma.G[g]}</svg>'+(text(t,526,17,13.5,'#c3ccdd',500,'end')[0] if t else '')),f'grub/icons/{n}.png',532,24)
os.makedirs('grub/icons',exist_ok=True)
for a in (('usb-try','play','Runs from the USB drive'),('usb-install','download'),('usb-safe','display','If the screen freezes (nomodeset)'),('usb-keep','usb','Persistence'),('usb-ram','chip','USB can be removed'),('usb-disk','disk'),('usb-test','info'),('usb-lang','globe'),
          ('dz-main','play'),('dz-old','restart'),('dz-recovery','shield'),('dz-windows','dock'),('dz-other','disk'),('dz-uefi','sliders'),('dz-more','layers')): line(*a)
UD='<path transform="translate(@ 0)" d="M14.500 17V8.500M11.500 11.500l3-3 3 3M25.500 8.500V17M22.500 14l3 3 3-3" fill="none" stroke="#dfe6f3" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'
def keys(n,ks):
    b='';x=0
    for k,w,t,tw in ks: b+=f'<rect x="{x}" y="0" width="{w}" height="25" rx="7" fill="#2f384d"/>'+(UD.replace('@',str(x)) if k=='UD' else text(k,x+w/2,17,13,'#dfe6f3',500,'middle')[0])+text(t,x+w+8,17,13.5,'#9aa5bb')[0]; x+=w+8+tw+24
    x-=24; png(svg(x,25,b),f'grub/{n}.png',x,25)
K=[('UD',40,'Choose',45),('Enter',49,'Start',29),('E',26,'Edit',23)]; keys('keys',K); keys('keys-usb',K+[('F2',32,'Language',58)])
# ---- boot screen
png(svg(64,64,mark),'plymouth/logo.png',135,135); png(svg(64,64,mark),'plymouth/logo-off.png',101,101); png(svg(200,60,word(100,46,44,'middle')),'plymouth/word.png',200,60)
for n,c in (('track','#2f384d'),('fill','#6ea6ff')): png(svg(4,4,f'<rect width="4" height="4" fill="{c}"/>'),f'plymouth/{n}.png',4,4)
png(svg(12,12,'<circle cx="6" cy="6" r="5" fill="#dfe6f3"/>'),'plymouth/bullet.png',12,12)
for n,t in (('off','Shutting down'),('restart','Restarting'),('update','Installing updates')): png(txt(t,360,40,26,'#dfe6f3',600),f'plymouth/{n}.png',360,40)
M=dict(start='Starting devzOS',stop='Closing everything safely',update2='Do not switch the computer off',disk='Checking the disk',net='Connecting to the network',login='Opening the login screen',apache='Starting Apache',mysql='Starting MySQL',php='Starting PHP',pg='Starting PostgreSQL',redis='Starting Redis',docker='Starting Docker',live='Preparing the live desktop',mysqloff='Stopping MySQL safely',pgoff='Stopping PostgreSQL safely',ask='Type the disk password')
for n,t in M.items(): png(txt(t,360,30,15,'#aab4c9'),f'plymouth/m-{n}.png',360,30)
