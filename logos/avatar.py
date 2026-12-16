import math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
F="fuentes/fontsource-bricolage-grotesque-5.3.0/files/bricolage-grotesque-latin-800-normal.woff2"
font=TTFont(F); gs=font.getGlyphSet(); cmap=font.getBestCmap()
AZ,TI,AM,BL="#2442F0","#0E1433","#FFD23F","#FFFFFF"
SK=math.tan(math.radians(9))
def glifo(ch,size,x0,y0):
    s=size/1000; g=cmap[ord(ch)]; pen=SVGPathPen(gs)
    gs[g].draw(TransformPen(pen,(s,0,-SK*s,-s,x0,y0))); bp=BoundsPen(gs); gs[g].draw(bp)
    return pen.getCommands(), [v*s for v in bp.bounds]
def hoja(cx,cy,w,ang):
    h=w*1.28; c=w*0.36; r=w*0.12; x,y=-w/2,-h/2
    d=f"M{x+r} {y} H{x+w-c} L{x+w} {y+c} V{y+h-r} Q{x+w} {y+h} {x+w-r} {y+h} H{x+r} Q{x} {y+h} {x} {y+h-r} V{y+r} Q{x} {y} {x+r} {y} Z"
    f=f"M{x+w-c} {y} V{y+c*0.8} Q{x+w-c} {y+c} {x+w-c*0.8} {y+c} H{x+w} Z"
    return f'<g transform="translate({cx} {cy}) rotate({ang})"><path d="{d}" fill="{AM}"/><path d="{f}" fill="{TI}" opacity=".22"/></g>'
def avatar(fondo=AZ, letra=BL, S=1080):
    size=760
    d,(x0,y0,x1,y1)=glifo("p",size,0,0)
    # centrar ópticamente la p (con su descendente)
    w=x1-x0; h=y1-y0
    ox=S/2-(x0+w/2)-40; oy=S/2+ (y0+y1)/2 + 70
    d,_=glifo("p",size,ox,oy)
    lineas="".join(f'<rect x="{150-ln}" y="{y}" width="{ln}" height="44" rx="22" fill="{AM}"/>' for ln,y in [(170,430),(120,520),(70,610)])
    lineas=f'<g transform="translate({ox-175} 0)">{lineas}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}" width="{S}" height="{S}">'
            f'<rect width="{S}" height="{S}" fill="{fondo}"/>{lineas}<path d="{d}" fill="{letra}"/>{hoja(ox+w*0.98+60, 300, 170, 14)}</svg>')
open("logos/v2/printo-avatar.svg","w").write(avatar())
open("logos/v2/printo-avatar-tinta.svg","w").write(avatar(TI,BL))
