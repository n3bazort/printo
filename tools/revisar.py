"""Renderiza tableros .dc.html localmente (blobs -> archivos locales) para revisarlos."""
import re, sys, pathlib
from playwright.sync_api import sync_playwright
R=pathlib.Path("/mnt/user-data/outputs/artifacts/9820b580-1d9d-47b0-884b-3473612243ca/project")
L="/home/claude/printo/"
BLOBS={"3a2c41e33c5059835a3ace1a655c8d94":"fotos/f1_clase.jpg","6b4d5f6377cb4508256bf1aa2053cba7":"fotos/f2_retiro.jpg","b06a8f9e068b8b9781e9dce59cca18a1":"fotos/f3_amigas.jpg","0c53b007de88aa5ec91232c2bededbc9":"fotos/f4_ciber.jpg",
"3811553ccdc5629ea647ec78dfe11a5a":"fotos/n_medicina.jpg","1f6b9eca9942b3647e3817bc05d35109":"fotos/n_arquitectura.jpg","c2f0d0339676dcc7deba982a05b64a21":"fotos/n_enfermeria.jpg","17ab8d37659944fd976dda5f777e48e8":"fotos/n_biologia.jpg",
"22187fa9a703213fdbd48c2c5f05248a":"logos/v2/printo-palabra.svg","86f60392354f88e2036fe6bb3d156693":"logos/v2/printo-palabra-blanca.svg","c72836e419a93cfe20375fd8af1df242":"logos/v2/printo-palabra-tinta.svg","132fee60aeb9221d291b1ea5ee888bb6":"logos/v2/printo-veloz.svg","7b791c4ca7976cd62e40954fe141281f":"logos/v2/printo-veloz-blanca.svg","4df753dfdf8a212059c7aa257ae43ea7":"logos/v2/printo-horizontal.svg","6d11ab69a822acfcc393c778e74ee348":"logos/v2/printo-horizontal-negativo.svg","4746f7c561d42dcc5f361a919c630583":"logos/v2/printo-con-promesa.svg","cdcfce1340e2d720e3c32759d3721f47":"logos/v2/printo-icono.svg"}
import json
try: BLOBS.update(json.load(open("/home/claude/printo/blobs_extra.json")))
except Exception: pass
def render(nombres, escala=0.42):
    out=[]
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for n in nombres:
            s=(R/n).read_text("utf-8")
            w,h=map(int,re.search(r'"\$preview":\{"width":(\d+),"height":(\d+)\}',s).groups())
            s=re.sub(r'/_blob/([0-9a-f]+)',lambda m:"file://"+L+BLOBS.get(m.group(1),"x"),s)
            s=s.replace('<script src="./support.js"></script>','')
            tmp=pathlib.Path(f"/tmp/rev/{n}.html"); tmp.write_text(s,"utf-8")
            pg=b.new_page(viewport={"width":w,"height":h}); pg.goto("file://"+str(tmp)); pg.wait_for_timeout(900)
            png=f"/tmp/rev/{n}.png"; pg.screenshot(path=png); pg.close(); out.append(png)
        b.close()
    from PIL import Image
    ims=[Image.open(f) for f in out]; ims=[i.resize((int(i.width*escala),int(i.height*escala))) for i in ims]
    W=sum(i.width for i in ims)+10*len(ims); H=max(i.height for i in ims)
    o=Image.new("RGB",(W,H),"gray"); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width+10
    o.save("/tmp/rev/hoja.png"); print("ok", len(out))
if __name__=="__main__": render(sys.argv[1:])
