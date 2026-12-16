import json, os, datetime
R="/mnt/user-data/outputs/artifacts/9820b580-1d9d-47b0-884b-3473612243ca/project"
AZ,TI,PA,BL,AM,VE,CO,AC,GR,LI="#2442F0","#0E1433","#F6F3EC","#FFFFFF","#FFD23F","#0E9F5E","#FF5C39","#E6EAFF","#5B6178","#DDD8CC"
ICON="/_blob/cdcfce1340e2d720e3c32759d3721f47"; HOR="/_blob/4df753dfdf8a212059c7aa257ae43ea7"; NEG="/_blob/6d11ab69a822acfcc393c778e74ee348"
PROM="/_blob/4746f7c561d42dcc5f361a919c630583"; PALB="/_blob/86f60392354f88e2036fe6bb3d156693"
PAL="/_blob/22187fa9a703213fdbd48c2c5f05248a"; PALT="/_blob/c72836e419a93cfe20375fd8af1df242"; VEL="/_blob/132fee60aeb9221d291b1ea5ee888bb6"; VELB="/_blob/7b791c4ca7976cd62e40954fe141281f"
FOT={"clase":"/_blob/3a2c41e33c5059835a3ace1a655c8d94","retiro":"/_blob/6b4d5f6377cb4508256bf1aa2053cba7","amigas":"/_blob/b06a8f9e068b8b9781e9dce59cca18a1","ciber":"/_blob/0c53b007de88aa5ec91232c2bededbc9","med":"/_blob/3811553ccdc5629ea647ec78dfe11a5a","arq":"/_blob/1f6b9eca9942b3647e3817bc05d35109","enf":"/_blob/c2f0d0339676dcc7deba982a05b64a21","bio":"/_blob/17ab8d37659944fd976dda5f777e48e8"}
D="font-family:'Bricolage Grotesque','DM Sans',sans-serif;font-weight:800;letter-spacing:-0.03em"
S="font-family:'DM Sans',system-ui,sans-serif"
def resal(t,col=AM,txt=TI): return f'<span style="background:{col};color:{txt};padding:0 14px;border-radius:12px;box-decoration-break:clone;-webkit-box-decoration-break:clone">{t}</span>'
def pills(n,ahead=True,col=AC,w=96,h=32,gap=14):
    p="".join(f'<div style="width:{w}px;height:{h}px;border-radius:{h//2}px;background:{col}"></div>' for _ in range(n))
    a=f'<div style="width:{w}px;height:{h}px;border-radius:{h//2}px;background:{AM};margin-left:{gap*3}px"></div>' if ahead else ""
    return f'<div style="display:flex;gap:{gap}px;align-items:center" aria-hidden="true">{p}{a}</div>'
def check(sz=40,col=AZ,sw=6): return f'<svg width="{sz}" height="{sz}" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7" fill="none" stroke="{col}" stroke-width="{sw/sz*24:.2f}" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def hoja(w=260,col=BL,corner=AM):
    h=int(w*1.3); c=int(w*.3)
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" aria-hidden="true"><path d="M16 0 H{w-c} L{w} {c} V{h-16} Q{w} {h} {w-16} {h} H16 Q0 {h} 0 {h-16} V16 Q0 0 16 0Z" fill="{col}"/><path d="M{w-c} 0 V{c-14} Q{w-c} {c} {w-c+14} {c} H{w}Z" fill="{corner}"/></svg>'
def page(title,w,h,body):
    return f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700;12..96,800&amp;family=DM+Sans:wght@400;500;700&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0}}
</style>
</helmet>
<div style="width: {w}px; height: {h}px; box-sizing: border-box; position: relative; overflow: hidden; {S}; color: {TI}">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''
B={}
# ---------- PERFIL IG (1080x1080)
dest=[("¿Cómo?","M4 12h16M12 4v16"),("Cédula","M3 6h18v12H3zM7 10h4M7 14h6"),("Precios","M12 3v18M16 7H10a3 3 0 0 0 0 6h4a3 3 0 0 1 0 6H8"),("Cibers","M3 10l9-6 9 6v10H3zM9 20v-6h6v6"),("Ayuda","M9 9a3 3 0 1 1 4 2.8V14M12 18h.01")]
dh="".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:12px"><div style="width:132px;height:132px;border-radius:66px;border:4px solid {LI};display:flex;align-items:center;justify-content:center;background:{AZ if i==0 else BL}"><svg width="56" height="56" viewBox="0 0 24 24" aria-hidden="true"><path d="{p}" fill="none" stroke="{BL if i==0 else AZ}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></div><div style="font-size:24px;font-weight:500">{t}</div></div>' for i,(t,p) in enumerate(dest))
B["Main.dc.html"]=("Perfil de Instagram",1080,1080,f'''<div style="position:absolute;inset:0;background:{PA}"></div>
<div style="position:absolute;left:72px;top:72px;right:72px;display:flex;flex-direction:column;gap:40px">
<div style="display:flex;align-items:center;gap:48px"><img src="/_blob/c9cc65c1470b22861e9da8c79bfdaf29" alt="Foto de perfil de Printo" style="width:220px;height:220px;border-radius:110px"><div style="display:flex;flex-direction:column;gap:6px"><div style="{D};font-size:64px">printo.ec</div><div style="font-size:26px;color:{GR}">Ejemplo de @ sugerido · verifica que esté libre</div></div></div>
<div style="display:flex;flex-direction:column;gap:10px;font-size:30px;line-height:42px"><b>Printo · Imprime sin fila 🖨️</b>
<span>Mándalo desde tu celu, paga con Deuna y solo retira.</span><span>📍 Cibers aliados cerca de tu U</span><span>👇 Encuentra tu ciber o súmalo a Printo</span><span style="color:{AZ};font-weight:700">printo.ec</span></div>
<div style="display:flex;gap:16px"><div style="flex:1;height:72px;border-radius:14px;background:{AZ};color:{BL};font-weight:700;font-size:28px;display:flex;align-items:center;justify-content:center">Seguir</div><div style="flex:1;height:72px;border-radius:14px;background:{BL};border:2px solid {LI};font-weight:700;font-size:28px;display:flex;align-items:center;justify-content:center">Enviar mensaje</div></div>
<div style="display:flex;justify-content:space-between">{dh}</div>
<div style="font-size:22px;color:{GR}">Portadas de historias destacadas: ¿Cómo? · Cédula · Precios · Cibers · Ayuda</div></div>''')
# ---------- POSTS 1080x1350
B["Post-1-Lanzamiento.dc.html"]=("Post 1 · Lanzamiento",1080,1350,f'''<div style="position:absolute;inset:0;background:{AZ}"></div>
<div style="position:absolute;right:-60px;top:120px;transform:rotate(-8deg)">{hoja(420)}</div>
<div style="position:absolute;left:80px;top:80px"><img src="{VELB}" alt="Printo" style="height:130px"></div>
<div style="position:absolute;left:80px;bottom:300px;right:80px;{D};color:{BL};font-size:150px;line-height:138px">¿Fila?<br>{resal("ni de chiste.")}</div>
<div style="position:absolute;left:80px;bottom:150px;right:80px;color:{BL};font-size:38px;line-height:50px;font-weight:500">Imprime desde tu celular y solo pasa a retirar.</div>
<div style="position:absolute;left:80px;bottom:80px">{pills(5,True,"#4A63F5",72,24,12)}</div>''')
pasos=[("1","Sube","tu PDF o la foto de tu cédula"),("2","Paga","con Deuna, el monto exacto"),("3","Espera","te avisamos cuando está listo"),("4","Retira","con tu código de 4 números")]
ph="".join(f'<div style="display:flex;gap:32px;align-items:center;background:{BL};border-radius:24px;padding:32px 40px"><div style="{D};font-size:72px;width:90px;height:90px;border-radius:45px;background:{AZ if i<3 else VE};color:{BL if i<3 else TI};display:flex;align-items:center;justify-content:center;flex:none">{n}</div><div><div style="{D};font-size:56px;line-height:60px">{t}</div><div style="font-size:32px;color:{GR}">{s}</div></div></div>' for i,(n,t,s) in enumerate(pasos))
B["Post-2-Como-funciona.dc.html"]=("Post 2 · Cómo funciona",1080,1350,f'''<div style="position:absolute;inset:0;background:{PA}"></div>
<div style="position:absolute;left:72px;top:72px;right:72px;display:flex;flex-direction:column;gap:26px">
<div style="{D};font-size:96px;line-height:92px">Así de <span style="color:{AZ}">fácil</span></div>{ph}</div>
<img src="{HOR}" alt="Printo" style="position:absolute;left:72px;bottom:64px;height:80px">''')
pgs="".join(f'<div style="width:150px;height:200px;border-radius:12px;background:{BL};border:{"6px solid "+AZ if i in (1,2,4) else "3px solid "+LI};position:relative;opacity:{1 if i in (1,2,4) else .45}">{"<div style=\"position:absolute;left:24px;top:40px;width:100px;height:70px;border-radius:8px;background:"+CO+"\"></div>" if i==4 else ""}<div style="position:absolute;left:18px;bottom:18px;right:18px;height:10px;border-radius:5px;background:{LI}"></div><div style="position:absolute;left:18px;bottom:38px;width:70px;height:10px;border-radius:5px;background:{LI}"></div></div>' for i in range(6))
B["Post-3-Paga-solo-lo-que-imprimes.dc.html"]=("Post 3 · Paga solo lo que imprimes",1080,1350,f'''<div style="position:absolute;inset:0;background:{TI}"></div>
<div style="position:absolute;left:80px;top:90px;right:80px;{D};color:{BL};font-size:112px;line-height:108px">Paga solo<br>lo que {resal("imprimes.")}</div>
<div style="position:absolute;left:80px;top:470px;display:grid;grid-template-columns:repeat(3,150px);gap:30px">{pgs}</div>
<div style="position:absolute;left:80px;right:80px;bottom:200px;color:{BL};font-size:36px;line-height:50px">Eliges las páginas en tu celular y el color se cobra <b style="color:{AM}">solo donde hay color</b>.</div>
<img src="{PALB}" alt="Printo" style="position:absolute;left:80px;bottom:80px;height:70px">''')
def ced(lbl,top):
    return f'<div style="width:400px;height:252px;border-radius:22px;background:{BL};box-shadow:0 0 0 3px {LI};position:relative;overflow:hidden"><div style="height:{56 if top else 0}px;background:{AZ}"></div><div style="position:absolute;left:30px;top:{86 if top else 40}px;width:{110 if top else 0}px;height:130px;border-radius:12px;background:{AC}"></div>{"".join(f"<div style=\"position:absolute;left:{170 if top else 30}px;top:{(96 if top else 50)+k*40}px;width:{180-k*30}px;height:14px;border-radius:7px;background:{LI}\"></div>" for k in range(4))}{"" if top else f"<div style=\"position:absolute;right:40px;top:50px;width:100px;height:120px;border-radius:50px;border:6px solid {LI}\"></div>"}<div style="position:absolute;right:16px;bottom:12px;font-size:20px;color:{GR}">{lbl}</div></div>'
B["Post-4-Cedula.dc.html"]=("Post 4 · Cédula en una hoja",1080,1350,f'''<div style="position:absolute;inset:0;background:{AC}"></div>
<div style="position:absolute;left:80px;top:90px;right:80px;{D};font-size:104px;line-height:100px">Tu cédula,<br><span style="color:{AZ}">frente y reverso,</span><br>en una hoja.</div>
<div style="position:absolute;left:140px;top:560px;width:800px;height:560px;background:{BL};border-radius:16px;box-shadow:0 0 0 2px {LI};display:flex;gap:40px;justify-content:center;padding-top:70px;box-sizing:border-box;transform:rotate(-2deg)"><div style="transform:scale(.82);transform-origin:top center">{ced("frente",True)}</div><div style="transform:scale(.82);transform-origin:top center">{ced("reverso",False)}</div></div>
<div style="position:absolute;left:80px;right:80px;bottom:80px;font-size:34px;line-height:46px">Le tomas foto y la <b>recortamos y enderezamos solos</b>. Tamaño real, lista para entregar.</div>''')
B["Post-5-Codigo.dc.html"]=("Post 5 · Di tu código",1080,1350,f'''<div style="position:absolute;inset:0;background:{AM}"></div>
<div style="position:absolute;left:80px;top:100px;right:80px;{D};font-size:110px;line-height:104px">Llegas,<br>muestras tu código<br>y te vas.</div>
<div style="position:absolute;left:80px;right:80px;top:600px;height:330px;background:{TI};border-radius:32px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px"><div style="color:{AM};font-size:30px;font-weight:700;letter-spacing:.1em">TU CÓDIGO DE RETIRO</div><div style="{D};color:{BL};font-size:190px;letter-spacing:.18em;line-height:190px">4827</div></div>
<div style="position:absolute;left:80px;bottom:90px;display:flex;align-items:center;gap:18px;font-size:38px;font-weight:700">{check(56,TI,7)} Sin fila. Sin USB. Sin contar hojas.</div>''')
B["Post-6-Antes-y-despues.dc.html"]=("Post 6 · Sin Printo / Con Printo",1080,1350,f'''<div style="position:absolute;left:0;top:0;width:1080px;height:675px;background:{BL}"></div>
<div style="position:absolute;left:0;top:675px;width:1080px;height:675px;background:{AZ}"></div>
<div style="position:absolute;left:80px;top:80px;font-size:30px;font-weight:700;color:{CO};letter-spacing:.08em">SIN PRINTO</div>
<div style="position:absolute;left:80px;top:130px;right:80px;{D};font-size:76px;line-height:78px">7:52 am. Prueba a las 8.<br>Fila en el ciber: 15 personas.</div>
<div style="position:absolute;left:80px;top:470px">{pills(9,False,LI,72,30,12)}</div>
<div style="position:absolute;left:80px;top:755px;font-size:30px;font-weight:700;color:{AM};letter-spacing:.08em">CON PRINTO</div>
<div style="position:absolute;left:80px;top:805px;right:80px;{D};font-size:76px;line-height:78px;color:{BL}">Lo mandaste a las 7:40.<br>Ya está impreso.</div>
<div style="position:absolute;left:80px;bottom:110px;display:flex;gap:14px;align-items:center">{pills(6,True,"#4A63F5",72,30,12)}</div>
<img src="{PALB}" alt="Printo" style="position:absolute;right:80px;bottom:90px;height:70px">''')
# ---------- ANUNCIOS FEED 1080x1080 (estudiantes)
B["Anuncio-E1-Desde-clase.dc.html"]=("Anuncio estudiantes · Desde clase",1080,1080,f'''<div style="position:absolute;inset:0;background:{PA}"></div>
<div style="position:absolute;left:640px;top:120px;transform:rotate(6deg)"><div style="width:340px;height:640px;border-radius:52px;background:{TI};padding:22px;box-sizing:border-box"><div style="width:100%;height:100%;border-radius:34px;background:{BL};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px"><div style="width:84px;height:84px;border-radius:42px;background:{VE};display:flex;align-items:center;justify-content:center">{check(52,TI,7)}</div><div style="{D};font-size:40px">¡Listo!</div><div style="font-size:18px;color:{GR}">Tu código</div><div style="{D};font-size:58px;letter-spacing:.14em;color:{AZ}">5190</div></div></div></div>
<div style="position:absolute;left:72px;top:110px;width:560px;{D};font-size:100px;line-height:96px">Mándalo desde clase.<br>{resal("Retíralo")}<br>en el recreo.</div>
<div style="position:absolute;left:72px;top:610px;width:540px;font-size:32px;line-height:44px">Sube tu PDF, paga con Deuna y pasa a retirar con tu código. Cero fila.</div>
<div style="position:absolute;left:72px;bottom:80px;height:84px;padding:0 40px;border-radius:14px;background:{AZ};color:{BL};font-size:32px;font-weight:700;display:flex;align-items:center">Escanea el QR de tu ciber</div>''')
B["Anuncio-E2-Tesis.dc.html"]=("Anuncio estudiantes · Tesis",1080,1080,f'''<div style="position:absolute;inset:0;background:{AZ}"></div>
<div style="position:absolute;left:600px;top:300px;transform:rotate(-6deg)">{hoja(360)}</div>
<div style="position:absolute;left:640px;top:250px;transform:rotate(4deg)">{hoja(360,BL,AM)}</div>
<div style="position:absolute;left:72px;top:100px;width:600px;{D};color:{BL};font-size:104px;line-height:100px">Tu tesis impresa {resal("antes")} que tu café.</div>
<div style="position:absolute;left:72px;top:600px;width:480px;color:{BL};font-size:32px;line-height:44px">Color solo en las páginas que lo tienen. Pagas exacto, por Deuna.</div>
<img src="{PALB}" alt="Printo" style="position:absolute;left:72px;bottom:80px;height:80px">''')
# ---------- ANUNCIOS cibers
B["Anuncio-C1-Hora-pico.dc.html"]=("Anuncio cibers · Hora pico",1080,1080,f'''<div style="position:absolute;inset:0;background:{TI}"></div>
<div style="position:absolute;left:72px;top:90px;font-size:28px;font-weight:700;color:{AM};letter-spacing:.1em">PARA DUEÑOS DE CIBERS Y COPIADORAS</div>
<div style="position:absolute;left:72px;top:150px;right:72px;{D};color:{BL};font-size:104px;line-height:100px">Atiende más gente en hora pico, {resal("sin fila.")}</div>
<div style="position:absolute;left:72px;top:560px;display:flex;flex-direction:column;gap:22px;color:{BL};font-size:34px">{"".join(f'<div style="display:flex;gap:18px;align-items:center">{check(44,AM,6)}<span>{t}</span></div>' for t in ["Cobras antes de imprimir, directo a tu Deuna","El precio se calcula solo con tus tarifas","Se imprime solo en tu impresora"])}</div>
<div style="position:absolute;left:72px;bottom:80px;height:84px;padding:0 40px;border-radius:14px;background:{AM};color:{TI};font-size:32px;font-weight:700;display:flex;align-items:center">Registra tu ciber gratis</div>
<img src="{PALB}" alt="Printo" style="position:absolute;right:72px;bottom:90px;height:66px">''')
chats="".join(f'<div style="display:flex;gap:14px;align-items:center;padding:14px 0;border-bottom:2px solid {LI}"><div style="width:52px;height:52px;border-radius:26px;background:{LI}"></div><div style="flex:1"><div style="height:14px;width:{160+k*23%90}px;border-radius:7px;background:{GR};opacity:.5"></div><div style="font-size:20px;color:{GR};margin-top:8px">📎 archivo_final_FINAL{k}.pdf</div></div><div style="width:36px;height:36px;border-radius:18px;background:{CO};color:{TI};font-size:18px;font-weight:700;display:flex;align-items:center;justify-content:center">{k+2}</div></div>' for k in range(5))
B["Anuncio-C2-WhatsApp.dc.html"]=("Anuncio cibers · Chao a los 200 chats",1080,1080,f'''<div style="position:absolute;inset:0;background:{PA}"></div>
<div style="position:absolute;left:72px;top:90px;width:560px;{D};font-size:96px;line-height:94px">Chao a los 200 chats con PDFs.</div>
<div style="position:absolute;left:72px;top:520px;width:520px;font-size:32px;line-height:44px">Con Printo los pedidos llegan <b>pagados, ordenados y con su código</b>. Tú solo entregas.</div>
<div style="position:absolute;left:640px;top:110px;width:370px;background:{BL};border-radius:28px;padding:20px 26px;box-sizing:border-box;box-shadow:0 0 0 3px {LI};transform:rotate(3deg)">{chats}</div>
<div style="position:absolute;left:72px;bottom:80px;height:84px;padding:0 40px;border-radius:14px;background:{AZ};color:{BL};font-size:32px;font-weight:700;display:flex;align-items:center">Pruébalo gratis un mes</div>''')
# ---------- HISTORIAS 1080x1920
B["Historia-E-Estudiantes.dc.html"]=("Historia estudiantes",1080,1920,f'''<div style="position:absolute;inset:0;background:{AZ}"></div>
<div style="position:absolute;left:80px;top:260px"><img src="{VELB}" alt="Printo" style="height:120px"></div>
<div style="position:absolute;left:80px;top:440px;right:80px;{D};color:{BL};font-size:150px;line-height:140px">¿Fila?<br>{resal("ni de chiste.")}</div>
<div style="position:absolute;left:80px;top:820px;right:80px;display:flex;flex-direction:column;gap:26px">{"".join(f'<div style="display:flex;gap:26px;align-items:center;background:{BL};border-radius:24px;padding:30px 36px"><div style="{D};font-size:56px;width:80px;height:80px;border-radius:40px;background:{AM};display:flex;align-items:center;justify-content:center;flex:none">{n}</div><div style="font-size:42px;font-weight:700">{t}</div></div>' for n,t in [("1","Sube tu PDF o tu cédula"),("2","Paga con Deuna"),("3","Retira con tu código")])}</div>
<div style="position:absolute;left:80px;right:80px;bottom:330px;height:110px;border-radius:55px;background:{AM};color:{TI};font-size:42px;font-weight:700;display:flex;align-items:center;justify-content:center">Escanea el QR en tu ciber ↑</div>''')
B["Historia-C-Cibers.dc.html"]=("Historia cibers",1080,1920,f'''<div style="position:absolute;inset:0;background:{TI}"></div>
<div style="position:absolute;left:80px;top:260px;font-size:34px;font-weight:700;color:{AM};letter-spacing:.1em">¿TIENES UN CIBER?</div>
<div style="position:absolute;left:80px;top:330px;right:80px;{D};color:{BL};font-size:128px;line-height:122px">Que tus clientes manden, <span style="color:{AM}">paguen</span> y solo retiren.</div>
<div style="position:absolute;left:80px;top:900px;right:80px;background:{BL};border-radius:28px;padding:40px;box-sizing:border-box;display:flex;flex-direction:column;gap:20px">
<div style="display:flex;justify-content:space-between;align-items:baseline"><div style="{D};font-size:64px;letter-spacing:.14em;color:{AZ}">4827</div><div style="{D};font-size:48px">$0,74</div></div>
<div style="font-size:34px;font-weight:700">María Pérez</div><div style="font-size:28px;color:{GR}">3 hojas · doble cara · pago verificado</div>
<div style="height:84px;border-radius:14px;background:{VE};color:{TI};font-size:32px;font-weight:700;display:flex;align-items:center;justify-content:center">Entregar</div></div>
<div style="position:absolute;left:80px;right:80px;bottom:330px;height:110px;border-radius:55px;background:{AM};color:{TI};font-size:42px;font-weight:700;display:flex;align-items:center;justify-content:center">Registra tu ciber gratis ↑</div>''')
exec(open('/home/claude/printo/gen_nuevos.py',encoding='utf-8').read())
exec(open('/home/claude/printo/gen_feed.py',encoding='utf-8').read())
for f,(t,w,h,body) in B.items():
    open(f"{R}/{f}","w",encoding="utf-8").write(page(t,w,h,body))
# canvas.json
now=datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
boards={}; order=[]
def put(f,x,y,pg,title=None):
    t,w,h,_=B[f]; boards[f]={"x":x,"y":y,"w":w,"h":h,"page":pg,"title":t}; order.append(f)
put("Main.dc.html",0,0,"instagram")
for i,f in enumerate(["Post-1-Lanzamiento.dc.html","Post-2-Como-funciona.dc.html","Post-3-Paga-solo-lo-que-imprimes.dc.html"]): put(f,1160*(i+1),0,"instagram")
for i,f in enumerate(["Post-4-Cedula.dc.html","Post-5-Codigo.dc.html","Post-6-Antes-y-despues.dc.html"]): put(f,1160*(i+1),1350+120,"instagram")
put("Anuncio-E1-Desde-clase.dc.html",0,0,"anuncios"); put("Anuncio-E2-Tesis.dc.html",1160,0,"anuncios"); put("Historia-E-Estudiantes.dc.html",2320,0,"anuncios")
y2=1920+420
put("Anuncio-C1-Hora-pico.dc.html",0,y2,"anuncios"); put("Anuncio-C2-WhatsApp.dc.html",1160,y2,"anuncios"); put("Historia-C-Cibers.dc.html",2320,y2,"anuncios")
prev=json.load(open(f"{R}/canvas.json"))
exec(open("/home/claude/printo/gen_layout.py",encoding="utf-8").read())
canvas={"v":3,"createdOnFiles":prev["createdOnFiles"],"title":"Printo · Instagram y anuncios de Facebook","launch":{"view":"canvas","page":"instagram"},
 "pages":[{"id":"instagram","name":"Instagram"},{"id":"anuncios","name":"Anuncios Facebook/IG"},{"id":"fotos","name":"Creativos con foto"},{"id":"nichos","name":"Nichos por carrera"},{"id":"historias","name":"Storytelling"}],"boards":boards,"order":order,
 "notes":{"t1":{"x":0,"y":-300,"text":"Perfil y primeros posts del feed","kind":"title1","maxW":4560,"page":"instagram"},
  "t2":{"x":0,"y":-300,"text":"Anuncios para estudiantes","kind":"title1","maxW":3400,"page":"anuncios"},
  "t3":{"x":0,"y":y2-300,"text":"Anuncios para dueños de cibers","kind":"title1","maxW":3400,"page":"anuncios"},**NOTAS},
 "designSystems":prev.get("designSystems") or [{"title":"Printo","namespace":"printo","artifact":"https://claude.ai/artifact/3N5Asa4oEicK5VpHymvX1V","version":None,"copiedAt":now}]}
open(f"{R}/canvas.json","w").write(json.dumps(canvas,ensure_ascii=False,indent=1))
print(order)
