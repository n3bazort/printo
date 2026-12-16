import math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
F="fuentes/fontsource-bricolage-grotesque-5.3.0/files/bricolage-grotesque-latin-800-normal.woff2"
font=TTFont(F); gs=font.getGlyphSet(); cmap=font.getBestCmap(); upm=1000
xh=font["OS/2"].sxHeight
AZUL,TINTA,AMAR,PAPEL,BL="#2442F0","#0E1433","#FFD23F","#F6F3EC","#FFFFFF"
SK=math.tan(math.radians(9))   # inclinación hacia adelante
def palabra(size,x0,y0,track=-0.035):
    s=size/upm; x=x0; ds=[]; idot=None
    for ch in "printo":
        g=cmap[0x131] if ch=="i" else cmap[ord(ch)]
        pen=SVGPathPen(gs)
        # skew: x' = x + SK*(baseline - y)
        gs[g].draw(TransformPen(pen,(s,0,-SK*s,-s,x,y0)))
        ds.append(pen.getCommands())
        if ch=="i":
            bp=BoundsPen(gs); gs[g].draw(bp); xmin,_,xmax,_=bp.bounds
            idot=(x+(xmin+xmax)/2*s, (xmax-xmin)*s)
        x+=gs[g].width*s+track*size
    return " ".join(ds), x-x0, idot
def hoja_dot(cx,cy,ancho,ang=14,fill=AMAR,doblez=None):
    w=ancho*1.25; h=w*1.28; c=w*0.36; r=w*0.12
    x,y=-w/2,-h/2
    d=(f"M{x+r} {y} H{x+w-c} L{x+w} {y+c} V{y+h-r} Q{x+w} {y+h} {x+w-r} {y+h} H{x+r} Q{x} {y+h} {x} {y+h-r} V{y+r} Q{x} {y} {x+r} {y} Z")
    f=f"M{x+w-c} {y} V{y+c*0.8} Q{x+w-c} {y+c} {x+w-c*0.8} {y+c} H{x+w} Z"
    return (f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({ang})"><path d="{d}" fill="{fill}"/>'
            f'<path d="{f}" fill="{doblez or TINTA}" opacity="{0.22 if not doblez else 1}"/></g>')
def wordmark(size,x0,y0,col,dotfill=AMAR,lineas=False,lcol=None):
    d,ancho,(icx,iw)=palabra(size,x0,y0)
    top=y0-xh*size/upm                     # altura x
    cy=top-size*0.165; cx=icx+SK*(y0-cy)-size*0.012   # sigue la inclinación
    out=f'<path d="{d}" fill="{col}"/>'+hoja_dot(cx,cy,iw*1.05,14,dotfill,doblez=None)
    if lineas:
        lc=lcol or AMAR; L=""
        for k,(ln,dy) in enumerate([(0.55,0.18),(0.38,0.42),(0.22,0.66)]):
            yy=y0-xh*size/upm*(1-dy); hh=size*0.07
            L+=f'<rect x="{x0-size*0.12-ln*size+SK*(y0-yy):.1f}" y="{yy-hh/2:.1f}" width="{ln*size:.1f}" height="{hh:.1f}" rx="{hh/2:.1f}" fill="{lc}"/>'
        out=L+out
    return out,ancho
def icono(x,y,S):
    r=S*0.24; out=[f'<rect x="{x}" y="{y}" width="{S}" height="{S}" rx="{r}" fill="{AZUL}"/>']
    w,h=S*0.50,S*0.62; hx,hy=x+(S-w)/2,y+(S-h)/2; c=w*0.34
    out.append(f'<g transform="rotate(-6 {x+S/2} {y+S/2})"><path d="M{hx+w*0.08} {hy} H{hx+w-c} L{hx+w} {hy+c} V{hy+h-w*0.08} Q{hx+w} {hy+h} {hx+w-w*0.08} {hy+h} H{hx+w*0.08} Q{hx} {hy+h} {hx} {hy+h-w*0.08} V{hy+w*0.08} Q{hx} {hy} {hx+w*0.08} {hy} Z" fill="{PAPEL}"/>')
    out.append(f'<path d="M{hx+w-c} {hy} V{hy+c*0.82} Q{hx+w-c} {hy+c} {hx+w-c*0.82} {hy+c} H{hx+w} Z" fill="{AMAR}"/>')
    sw=S*0.075; cx,cy=hx+w*0.5,hy+h*0.62
    out.append(f'<path d="M{cx-w*0.24} {cy} L{cx-w*0.06} {cy+h*0.14} L{cx+w*0.27} {cy-h*0.17}" fill="none" stroke="{AZUL}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return "".join(out)
def svg(w,h,body,bg=None):
    b=f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{b}{body}</svg>'
o="logos/v2/"; import os; os.makedirs(o,exist_ok=True)
# palabra sola (azul), blanca, tinta
for nom,col,bg,dot in [("palabra",AZUL,None,AMAR),("palabra-blanca",BL,None,AMAR),("palabra-tinta",TINTA,None,AMAR)]:
    b,a=wordmark(220,40,250,col,dot); open(o+f"printo-{nom}.svg","w").write(svg(int(a+90),300,b,bg))
# con líneas de velocidad (firma de campaña)
b,a=wordmark(220,260,250,AZUL,AMAR,True,AMAR); open(o+"printo-veloz.svg","w").write(svg(int(260+a+60),300,b))
b,a=wordmark(220,260,250,BL,AMAR,True,AMAR); open(o+"printo-veloz-blanca.svg","w").write(svg(int(260+a+60),300,b))
# horizontal con ícono
b,a=wordmark(170,230,200,TINTA); open(o+"printo-horizontal.svg","w").write(svg(int(230+a+50),250,icono(20,35,180)+b))
b,a=wordmark(170,230,200,BL); open(o+"printo-horizontal-negativo.svg","w").write(svg(int(230+a+50),250,icono(20,35,180)+b,TINTA))
# con promesa
from fontTools.pens.svgPathPen import SVGPathPen as P
def texto(t,size,x0,y0,fnt=F):
    f2=TTFont(fnt); g2=f2.getGlyphSet(); c2=f2.getBestCmap(); s=size/1000; x=x0; ds=[]
    for ch in t:
        g=c2[ord(ch)]; pen=P(g2); g2[g].draw(TransformPen(pen,(s,0,0,-s,x,y0))); ds.append(pen.getCommands()); x+=g2[g].width*s
    return " ".join(ds),x-x0
b,a=wordmark(170,230,175,TINTA); t,ta=texto("imprime sin fila",50,236,245,"fuentes/fontsource-bricolage-grotesque-5.3.0/files/bricolage-grotesque-latin-700-normal.woff2")
open(o+"printo-con-promesa.svg","w").write(svg(int(230+max(a,ta)+50),280,icono(20,35,180)+b+f'<path d="{t}" fill="{AZUL}"/>'))
open(o+"printo-icono.svg","w").write(svg(512,512,icono(0,0,512)))
print(sorted(os.listdir(o)))
