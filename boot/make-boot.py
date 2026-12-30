#!/usr/bin/python3
# Draws the pictures for the GRUB menu and the boot screen
import os,sys,importlib.util
here=os.path.dirname(os.path.abspath(__file__)); sp=importlib.util.spec_from_file_location('ma',os.path.join(here,'..','make-assets.py')); ma=importlib.util.module_from_spec(sp); sp.loader.exec_module(ma); os.chdir(here); png=ma.png
svg=lambda w,h,b:f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{b}</svg>'
mark='<g fill="none" stroke="#5b9bff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"><path d="M14 12 34 32 14 52M36 53h15"/></g>'
word=lambda x,y,s,a='start':f'<text x="{x}" y="{y}" font-family="Figtree" font-weight="700" font-size="{s}" text-anchor="{a}" fill="#dfe6f3">devz<tspan fill="#6ea6ff">OS</tspan></text>'
txt=lambda t,w,h,s,c='#9aa5bb':svg(w,h,f'<text x="{w/2}" y="{h*.72}" font-family="Figtree" font-size="{s}" text-anchor="middle" fill="{c}">{t}</text>')
png(svg(240,60,f'<g transform="translate(0 4) scale(.8)">{mark}</g>'+word(66,44,46)),'grub/logo.png',240,60)
dim=ma.wall(1).replace('</svg>','<rect y="0" width="1440" height="900" fill="#0e1422" opacity=".72"/></svg>'); png(dim,'grub/background.png',1920,1080)
R=svg(44,44,'<rect width="44" height="44" rx="11" fill="#2f6fed"/>'); png(R,'/tmp/sel.png',44,44)
from gi.repository import GdkPixbuf
p=GdkPixbuf.Pixbuf.new_from_file('/tmp/sel.png'); os.remove('/tmp/sel.png'); c=11; q=[(0,c),(c,22),(33,c)]
for y,(yy,hh) in zip('n s'.replace(' ','c'),q):
    for x,(xx,ww) in zip('wce',q):
        n={'cc':'c','cw':'w','ce':'e','nc':'n','sc':'s'}.get(y+x,y+x); s=p.new_subpixbuf(xx,yy,ww,hh).copy(); s.savev(f'grub/sel_{n}.png','png',[],[])
png(svg(64,64,mark),'plymouth/logo.png',120,120); png(svg(200,56,word(100,42,42,'middle')),'plymouth/word.png',200,56)
png(svg(4,4,'<rect width="4" height="4" fill="#2f384d"/>'),'plymouth/track.png',4,4); png(svg(4,4,'<rect width="4" height="4" fill="#6ea6ff"/>'),'plymouth/fill.png',4,4)
png(svg(12,12,'<circle cx="6" cy="6" r="5" fill="#dfe6f3"/>'),'plymouth/bullet.png',12,12)
for n,t in(('off','Shutting down'),('restart','Restarting'),('update','Installing updates'),('ask','Type the disk password')): png(txt(t,320,34,19,'#aab4c9'),f'plymouth/{n}.png',320,34)
