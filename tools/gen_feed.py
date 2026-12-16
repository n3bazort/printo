# --- Feed de Instagram v2 (se ejecuta dentro de gen.py, después de gen_nuevos) ---
def foto_post(img, pos_y, titulo, sub, panel=AZ, txt=BL, extra="", alto=900):
    return f'''<div style="position:absolute;inset:0;background:{panel}"></div>
<img src="{img}" alt="" style="position:absolute;left:0;top:0;width:1080px;height:{alto}px;object-fit:cover;object-position:50% {pos_y}%">{extra}
<div style="position:absolute;left:64px;right:64px;top:{alto+48}px;{D};color:{txt};font-size:100px;line-height:100px">{titulo}</div>
<div style="position:absolute;left:64px;right:330px;bottom:56px;color:{txt};font-size:28px;line-height:38px">{sub}</div>
<img src="{VELB}" alt="Printo" style="position:absolute;right:64px;bottom:56px;height:62px">'''

# 1. Lanzamiento (rehecho: sin la hoja que estorbaba, con ilustración)
B["Post-1-Lanzamiento.dc.html"] = ("Feed 1 · Lanzamiento", 1080, 1350, f'''<div style="position:absolute;inset:0;background:{AZ}"></div>
<div style="position:absolute;left:72px;top:84px"><img src="{VELB}" alt="Printo" style="height:120px"></div>
{hojas_volando(640, 300, 230, 12)}{chispa(930, 230, 40, AM)}{chispa(560, 250, 22, BL, 20)}{chispa(990, 700, 26, BL)}
<div style="position:absolute;left:72px;right:72px;top:760px;{D};color:{BL};font-size:150px;line-height:150px">¿Fila?</div>
<div style="position:absolute;left:72px;top:920px;{D};font-size:130px;line-height:140px">{resal("ni de chiste.")}</div>
<div style="position:absolute;left:72px;right:72px;bottom:80px;color:{BL};font-size:36px;line-height:48px;font-weight:500">Imprime desde tu celular y solo pasa a retirar.</div>''')

# 2. Foto clase
B["Post-7-Foto-Clase.dc.html"] = ("Feed 2 · Mándalo desde clase", 1080, 1350, foto_post(FOT["clase"], 64, f'Mándalo {resal("desde clase.")}', "Sube tu PDF en un minuto y retíralo en el recreo."))

# 5. Foto amigas
B["Post-8-Foto-Amigas.dc.html"] = ("Feed 5 · Cero fila, más café", 1080, 1350, foto_post(FOT["amigas"], 82, f'Cero fila. {resal("Más café.")}', "Los minutos de la fila ahora son tuyos.", panel=TI))

# 7. Cédula (rehecho: foto del celular -> hoja)
B["Post-4-Cedula.dc.html"] = ("Feed 7 · Cédula en una hoja", 1080, 1350, f'''<div style="position:absolute;inset:0;background:{AC}"></div>
<div style="position:absolute;left:72px;top:84px;right:72px;{D};font-size:96px;line-height:96px">Tu cédula,<br><span style="color:{AZ}">frente y reverso,</span><br>en una hoja.</div>
{celular(250, f'<div style="width:100%;height:120px;border-radius:14px;background:{AC};position:relative;transform:rotate(-12deg)"><div style="position:absolute;left:12px;top:12px;width:46px;height:60px;border-radius:6px;background:{LI}"></div><div style="position:absolute;left:70px;top:18px;width:90px;height:10px;border-radius:5px;background:{LI}"></div><div style="position:absolute;left:70px;top:38px;width:70px;height:10px;border-radius:5px;background:{LI}"></div></div><div style="font-size:18px;color:{GR};margin-top:8px">foto torcida</div>', rot=-8, x=90, y=480)}
<svg style="position:absolute;left:380px;top:720px" width="180" height="80" viewBox="0 0 180 80" aria-hidden="true"><path d="M8 50 Q90 -10 160 40" fill="none" stroke="{TI}" stroke-width="7" stroke-linecap="round"/><path d="M140 22 L164 42 L136 54" fill="none" stroke="{TI}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>
<div style="position:absolute;left:560px;top:470px;width:430px;height:600px;background:{BL};border-radius:14px;box-shadow:0 18px 40px rgba(14,20,51,.18);transform:rotate(4deg);display:flex;flex-direction:column;align-items:center;gap:26px;padding-top:56px;box-sizing:border-box">
{"".join(f'<div style="width:300px;height:189px;border-radius:16px;background:{c};position:relative;box-shadow:0 0 0 2px {LI}"><div style="position:absolute;left:16px;top:16px;width:70px;height:92px;border-radius:8px;background:{d}"></div><div style="position:absolute;left:104px;top:26px;width:150px;height:12px;border-radius:6px;background:{LI}"></div><div style="position:absolute;left:104px;top:52px;width:110px;height:12px;border-radius:6px;background:{LI}"></div><div style="position:absolute;right:12px;bottom:10px;font-size:15px;color:{GR}">{t}</div></div>' for c,d,t in [(AC,LI,"frente"),("#FFF6DA",LI,"reverso")])}
<div style="font-size:18px;color:{GR}">derechita y en tamaño real</div></div>
{chispa(990, 470, 30, AM)}{chispa(540, 1090, 22, AZ)}
<div style="position:absolute;left:72px;right:72px;bottom:72px;font-size:32px;line-height:44px">Le tomas foto como salga: <b>la recortamos y enderezamos solos.</b></div>''')

# 3. Paga solo lo que imprimes (rehecho con selección de páginas tipo app)
pags = "".join(f'<div style="width:170px;height:226px;border-radius:12px;background:{BL};position:relative;{"box-shadow:0 0 0 6px "+AM if on else "opacity:.35"}">{"<div style=\"position:absolute;left:26px;top:46px;width:118px;height:80px;border-radius:10px;background:"+CO+"\"></div>" if col else ""}<div style="position:absolute;left:22px;right:22px;bottom:24px;height:10px;border-radius:5px;background:{LI}"></div><div style="position:absolute;left:22px;bottom:44px;width:80px;height:10px;border-radius:5px;background:{LI}"></div>{"<div style=\"position:absolute;right:-12px;top:-12px;width:44px;height:44px;border-radius:22px;background:"+AM+";display:flex;align-items:center;justify-content:center\">"+check(28,TI,5)+"</div>" if on else ""}<div style="position:absolute;left:10px;top:8px;font-size:18px;font-weight:700;color:{GR}">{n}</div></div>' for n,(on,col) in enumerate([(False,False),(True,False),(True,True),(False,False),(True,False),(False,True)],1))
B["Post-3-Paga-solo-lo-que-imprimes.dc.html"] = ("Feed 10 · Paga solo lo que imprimes", 1080, 1350, f'''<div style="position:absolute;inset:0;background:{TI}"></div>
<div style="position:absolute;left:72px;top:84px;right:72px;{D};color:{BL};font-size:104px;line-height:104px">Paga solo<br>lo que {resal("imprimes.")}</div>
<div style="position:absolute;left:96px;top:450px;display:grid;grid-template-columns:repeat(3,170px);gap:44px 60px">{pags}</div>
{chispa(960, 520, 34, AM)}{chispa(990, 900, 22, BL)}
<div style="position:absolute;left:72px;right:72px;bottom:150px;color:{BL};font-size:34px;line-height:46px">Tocas las páginas que quieres en tu celular. El color se cobra <b style="color:{AM}">solo donde hay color.</b></div>
<img src="{VELB}" alt="Printo" style="position:absolute;left:72px;bottom:64px;height:60px">''')

# 8. ¿De qué carrera eres?
carr = [("med","Medicina"),("bio","Biología"),("arq","Arquitectura"),("enf","Enfermería"),("der","Derecho"),("odo","Odontología"),("ing","Ingeniería")]
celdas = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:14px;transform:rotate({[-6,4,-3,5,-4,3,-5][i]}deg)">{icono_nicho(k, sz=136)}<div style="font-size:26px;font-weight:700;color:{TI}">{n}</div></div>' for i,(k,n) in enumerate(carr))
B["Post-9-Carreras.dc.html"] = ("Feed 8 · ¿De qué carrera eres?", 1080, 1350, f'''<div style="position:absolute;inset:0;background:{AM}"></div>
<div style="position:absolute;left:72px;top:84px;right:72px;{D};font-size:100px;line-height:100px">¿De qué carrera eres?</div>
<div style="position:absolute;left:72px;right:72px;top:330px;display:grid;grid-template-columns:repeat(3,1fr);gap:34px 20px;justify-items:center">{celdas}<div style="display:flex;flex-direction:column;align-items:center;gap:14px"><div style="width:136px;height:136px;border-radius:68px;background:{TI};color:{AM};{D};font-size:64px;display:flex;align-items:center;justify-content:center">+</div><div style="font-size:28px;font-weight:700">La tuya</div></div></div>
<div style="position:absolute;left:72px;right:72px;bottom:72px;font-size:32px;line-height:44px">Láminas, códigos, informes o planos: <b>cuéntanos qué imprimes</b> en los comentarios.</div>''')

# 9. Para cibers: el caos de los chats
B["Post-10-Cibers-Chats.dc.html"] = ("Feed 9 · ¿Tienes un ciber?", 1080, 1350, f'''<div style="position:absolute;inset:0;background:{PA}"></div>
<div style="position:absolute;left:72px;top:84px">{tag("¿TIENES UN CIBER?", TI, AM)}</div>
<div style="position:absolute;left:72px;top:180px;right:72px;{D};font-size:92px;line-height:92px">Tu WhatsApp no es una {resal("bodega de PDFs.")}</div>
{chats_card(64, 520, 540, 6, -4, "Chats sin leer")}
{burbuja(640, 540, "¿Me imprimes esto? 🙏", "izq", 3, BL, TI, 22)}{burbuja(660, 690, "¿Cuál era tu archivo?", "der", -2, AM, TI, 22)}{burbuja(630, 840, "📎 final_final_AHORA_SI.pdf", "izq", 2, BL, TI, 22)}
{chispa(1000, 560, 30, CO)}
<div style="position:absolute;left:72px;right:330px;bottom:72px;font-size:30px;line-height:42px">Con Printo los pedidos llegan <b>pagados, ordenados y con nombre.</b></div>
<img src="{VEL}" alt="Printo" style="position:absolute;right:72px;bottom:72px;height:62px">''')

FEED = [["Post-1-Lanzamiento.dc.html", "Post-7-Foto-Clase.dc.html", "Post-2-Como-funciona.dc.html"],
        ["Post-6-Antes-y-despues.dc.html", "Post-8-Foto-Amigas.dc.html", "Post-5-Codigo.dc.html"],
        ["Post-4-Cedula.dc.html", "Post-9-Carreras.dc.html", "Post-10-Cibers-Chats.dc.html"]]
