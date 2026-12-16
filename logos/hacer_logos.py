from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
F="fuentes/fontsource-bricolage-grotesque-5.3.0/files/bricolage-grotesque-latin-800-normal.woff2"
font=TTFont(F); gs=font.getGlyphSet(); cmap=font.getBestCmap(); upm=font["head"].unitsPerEm
AZUL,TINTA,AMAR,PAPEL="#2442F0","#0E1433","#FFD23F","#F6F3EC"
def texto(t,size,x0,y0,track=-0.02):
    """path d de un texto, baseline en y0"""
    s=size/upm; x=x0; ds=[]
    for ch in t:
        g=cmap[ord(ch)]; pen=SVGPathPen(gs)
        gs[g].draw(TransformPen(pen,(s,0,0,-s,x,y0))); ds.append(pen.getCommands())
        x+=gs[g].width*s+track*size
    return " ".join(ds), x-x0
def icono(x,y,S,fondo=True):
    """Hoja con esquina doblada (amarilla) y check: 'impreso y listo'."""
    r=S*0.24; w,h=S*0.50,S*0.62; hx,hy=x+(S-w)/2,y+(S-h)/2; c=w*0.34
    out=[]
    if fondo: out.append(f'<rect x="{x}" y="{y}" width="{S}" height="{S}" rx="{r}" fill="{AZUL}"/>')
    out.append(f'<path d="M{hx+w*0.08} {hy} H{hx+w-c} L{hx+w} {hy+c} V{hy+h-w*0.08} Q{hx+w} {hy+h} {hx+w-w*0.08} {hy+h} H{hx+w*0.08} Q{hx} {hy+h} {hx} {hy+h-w*0.08} V{hy+w*0.08} Q{hx} {hy} {hx+w*0.08} {hy} Z" fill="{PAPEL if fondo else "#FFFFFF"}"/>')
    out.append(f'<path d="M{hx+w-c} {hy} V{hy+c*0.82} Q{hx+w-c} {hy+c} {hx+w-c*0.82} {hy+c} H{hx+w} Z" fill="{AMAR}"/>')
    sw=S*0.07; cx,cy=hx+w*0.5,hy+h*0.62
    out.append(f'<path d="M{cx-w*0.24} {cy} L{cx-w*0.06} {cy+h*0.14} L{cx+w*0.27} {cy-h*0.17}" fill="none" stroke="{AZUL}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(out)
def svg(w,h,body,bg=None):
    b=f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{b}{body}</svg>'
# palabra
d,ancho=texto("printo",200,20,190)
bp=BoundsPen(gs)
open("logos/printo-palabra.svg","w").write(svg(int(ancho+40),250,f'<path d="{d}" fill="{AZUL}"/>'))
open("logos/printo-palabra-blanca.svg","w").write(svg(int(ancho+40),250,f'<path d="{d}" fill="#FFFFFF"/>',bg=None))
# horizontal: icono + palabra
d2,a2=texto("printo",150,200,170)
open("logos/printo-horizontal.svg","w").write(svg(int(200+a2+30),230,icono(20,25,170)+f'<path d="{d2}" fill="{TINTA}"/>'))
d3,a3=texto("printo",150,200,170)
open("logos/printo-horizontal-negativo.svg","w").write(svg(int(200+a3+30),230,icono(20,25,170)+f'<path d="{d3}" fill="#FFFFFF"/>',bg=TINTA))
# con promesa
d4,a4=texto("printo",150,200,150); d5,a5=texto("imprime sin fila",44,206,215,0)
open("logos/printo-con-promesa.svg","w").write(svg(int(200+max(a4,a5)+30),250,icono(20,25,170)+f'<path d="{d4}" fill="{TINTA}"/><path d="{d5}" fill="{AZUL}"/>'))
# icono app / foto de perfil
open("logos/printo-icono.svg","w").write(svg(512,512,icono(0,0,512)))
print("ok", ancho, a2)
