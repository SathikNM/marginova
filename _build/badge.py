"""Draws the Marginova course medal. Usage: python3 badge.py OUTFIT.woff2 LOGO-WHITE.svg "Course name" out.svg
Leave the course name empty for the blank medal the website uses (assets/img/medal.svg). award.js writes the name on it.
Needs: pip install fonttools brotli"""
import sys,re,math
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
fontp,logo,course,out=sys.argv[1:5]
def load(w): return instantiateVariableFont(TTFont(fontp),{"wght":w})
F={w:load(w) for w in (600,700)}
UPM=F[600]["head"].unitsPerEm
def glyphs(t,w):
    f=F[w];c=f.getBestCmap();gs=f.getGlyphSet()
    return [(gs[c[ord(x)]],f["hmtx"][c[ord(x)]][0]) for x in t],gs
def width(t,w,size,ls=0):
    return sum(a for _,a in glyphs(t,w)[0])*size/UPM+ls*(len(t)-1)
def line(t,w,size,cx,y,fill,ls=0):
    g,gs=glyphs(t,w);s=size/UPM;x=cx-width(t,w,size,ls)/2;d=""
    for gl,a in g:
        p=SVGPathPen(gs,lambda v:f"{v:.1f}");gl.draw(TransformPen(p,(s,0,0,-s,x,y)));d+=p.getCommands();x+=a*s+ls
    return f'<path fill="{fill}" d="{d}"/>'
def arc(t,w,size,r,fill,ls):
    g,gs=glyphs(t,w);s=size/UPM;pos=-width(t,w,size,ls)/2;d=""
    for gl,a in g:
        th=(pos+a*s/2)/r;c,n=math.cos(th),math.sin(th)
        bx,by=C+r*n,C-r*c;h=a*s/2
        p=SVGPathPen(gs,lambda v:f"{v:.1f}")
        gl.draw(TransformPen(p,(s*c,s*n,s*n,-s*c,bx-h*c,by-h*n)));d+=p.getCommands();pos+=a*s+ls
    return f'<path fill="{fill}" d="{d}"/>'
C=600;BLUE="#12398F";DEEP="#0B2768";SKY="#4F7DE0";GOLD="#F0AE1B"
def wave(r,amp,n,ph=0,steps=720,cy=600):
    P=[]
    for i in range(steps):
        a=2*math.pi*i/steps;q=r+amp*math.cos(n*a+ph);P.append(f"{C+q*math.sin(a):.1f} {cy-q*math.cos(a):.1f}")
    return "M"+"L".join(P)+"Z"
o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1200" viewBox="0 0 1200 1200" role="img" aria-label="Marginova badge: course completed, {course.replace("&","&amp;")}">',
'''<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFD978"/><stop offset=".45" stop-color="#F0AE1B"/><stop offset="1" stop-color="#C98506"/></linearGradient>
<radialGradient id="b" cx=".5" cy=".36" r=".68"><stop offset="0" stop-color="#1D4DB4"/><stop offset=".6" stop-color="#12398F"/><stop offset="1" stop-color="#0D2C74"/></radialGradient></defs>''']
# gold edge with banknote-style engraving
o.append(f'<path fill="url(#g)" d="{wave(548,11,48)}"/>')
for k in range(6):
    o.append(f'<path fill="none" stroke="#8A5A00" stroke-opacity=".55" stroke-width="1.6" d="{wave(516,15,48,k*math.pi/3)}"/>')
o.append(f'<circle cx="600" cy="600" r="488" fill="{DEEP}"/>')
# complete ring of ticks = 100% finished
t="".join(f"M{C+462*math.sin(a):.1f} {C-462*math.cos(a):.1f}L{C+476*math.sin(a):.1f} {C-476*math.cos(a):.1f}" for a in (2*math.pi*i/120 for i in range(120)))
o.append(f'<path stroke="{GOLD}" stroke-width="5" d="{t}"/>')
o.append('<circle cx="600" cy="600" r="450" fill="url(#b)"/>')
# faint engraved rosette behind the symbol
for k in range(12):
    o.append(f'<path fill="none" stroke="#7FA2F0" stroke-opacity=".17" stroke-width="1.6" d="{wave(150,52,12,k*math.pi/6,720,458)}"/>')
o.append('<circle cx="600" cy="600" r="450" fill="none" stroke="url(#g)" stroke-width="5"/>')
o.append(arc("COURSE COMPLETED",600,58,368,"#fff",9))
S=1.86
o.append(f'<g transform="translate({600-100*S},{458-93*S}) scale({S})"><path fill="#fff" d="M10 36L48 36L48 180L10 180ZM152 6L190 6L190 180L152 180Z"/><path fill="#8FB0FA" d="M54 36L97 88L97 146L54 94Z"/><path fill="{GOLD}" d="M103 88L146 6L146 82L103 146Z"/></g>')
# name band, folded round the medal
T,B=668,858
o.append(f'<path fill="#8A5A00" d="M30 {B}L100 {B}L100 {B+42}ZM1170 {B}L1100 {B}L1100 {B+42}Z"/>')
o.append(f'<path fill="url(#g)" d="M30 {T}H1170V{B}H30Z"/><path fill="#fff" d="M41 {T+11}H1159V{B-11}H41Z"/>')
def split(t):
    w=t.split();best=min(range(1,len(w)),key=lambda i:max(width(" ".join(w[:i]),700,1),width(" ".join(w[i:]),700,1)))
    return [" ".join(w[:best])," ".join(w[best:])]
name=course.split(":")[0]
if name:
  sz=min(112,980/width(name,700,1))
  mid=(T+B)/2
  if sz>=78 or " " not in name: o.append(line(name,700,sz,600,mid+sz*.35,BLUE))
  else:
    L=split(name);sz=min(72,980/max(width(x,700,1) for x in L))
    o+= [line(L[0],700,sz,600,mid-sz*.18,BLUE),line(L[1],700,sz,600,mid+sz*.88,BLUE)]
# wordmark from the logo file
p=re.findall(r'<path fill="#fff" transform="translate\(228,194\)" d="([^"]+)"',open(logo).read())[0]
k=.44;o.append(f'<path fill="#fff" transform="translate({600-368*k:.1f},950) scale({k})" d="{p}"/></svg>')
open(out,"w").write("\n".join(o))
