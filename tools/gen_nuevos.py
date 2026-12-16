# --- Tableros nuevos: fotos, nichos y storytelling (se ejecuta dentro de gen.py) ---
def chispa(x, y, r, col=AM, rot=0):
    """Destello de 4 puntas (estilo ilustración plana juvenil)."""
    k = r * 0.28
    d = f"M0 {-r} Q{k} {-k} {r} 0 Q{k} {k} 0 {r} Q{-k} {k} {-r} 0 Q{-k} {-k} 0 {-r}Z"
    return f'<svg style="position:absolute;left:{x-r}px;top:{y-r}px;overflow:visible" width="{2*r}" height="{2*r}" viewBox="{-r} {-r} {2*r} {2*r}" aria-hidden="true"><path d="{d}" fill="{col}" transform="rotate({rot})"/></svg>'


def sticker(x, y, txt, sub="", bg=AM, fg=TI, rot=-8, size=56):
    s2 = f'<div style="font-size:{int(size*0.42)}px;font-weight:700;letter-spacing:.06em;opacity:.85">{sub}</div>' if sub else ""
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;transform:rotate({rot}deg);background:{bg};color:{fg};'
            f'border-radius:22px;padding:18px 28px;box-shadow:0 0 0 6px {BL}">{s2}<div style="{D};font-size:{size}px;line-height:{size}px;letter-spacing:.12em">{txt}</div></div>')


def tag(txt, bg=AM, fg=TI):
    return f'<div style="display:inline-flex;align-items:center;height:56px;padding:0 26px;border-radius:28px;background:{bg};color:{fg};font-size:26px;font-weight:700;letter-spacing:.04em">{txt}</div>'


def icono_nicho(n, col=AZ, bg=BL, sz=190):
    p = {
        "med": f'<path d="M50 84 C20 64 8 46 8 32 a20 20 0 0 1 42-10 a20 20 0 0 1 42 10 c0 14-12 32-42 52z" fill="{CO}"/><path d="M14 46 h22 l8-14 l10 26 l8-12 h24" fill="none" stroke="{TI}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>',
        "bio": f'<ellipse cx="50" cy="50" rx="42" ry="36" fill="{VE}"/><circle cx="56" cy="46" r="15" fill="{AZ}"/><circle cx="60" cy="42" r="5" fill="{BL}"/><ellipse cx="26" cy="60" rx="9" ry="5" fill="{AM}" transform="rotate(-25 26 60)"/><ellipse cx="70" cy="70" rx="8" ry="4" fill="{AM}"/><circle cx="32" cy="34" r="4" fill="{TI}"/>',
        "arq": f'<rect x="8" y="10" width="84" height="80" rx="8" fill="{AZ}"/><path d="M20 76 V40 L50 22 L80 40 V76 Z M38 76 V56 H62 V76" fill="none" stroke="{BL}" stroke-width="5" stroke-linejoin="round"/><path d="M8 30 H92 M8 50 H92 M8 70 H92 M30 10 V90 M50 10 V90 M70 10 V90" stroke="{BL}" stroke-width="1" opacity=".35"/><path d="M60 92 L92 60 L92 92Z" fill="{AM}"/>',
        "enf": f'<rect x="14" y="14" width="72" height="72" rx="20" fill="{BL}" stroke="{AZ}" stroke-width="6"/><path d="M50 28 V72 M28 50 H72" stroke="{CO}" stroke-width="14" stroke-linecap="round"/>',
        "der": f'<path d="M50 14 V84 M30 84 H70 M18 30 H82" stroke="{TI}" stroke-width="6" stroke-linecap="round"/><path d="M18 30 L6 58 H30 Z M82 30 L70 58 H94 Z" fill="{AM}" stroke="{TI}" stroke-width="4" stroke-linejoin="round"/><circle cx="50" cy="14" r="7" fill="{AZ}"/>',
        "odo": f'<path d="M28 18 C14 18 10 34 14 48 C18 62 22 88 32 88 C40 88 40 66 50 66 C60 66 60 88 68 88 C78 88 82 62 86 48 C90 34 86 18 72 18 C62 18 58 24 50 24 C42 24 38 18 28 18Z" fill="{BL}" stroke="{AZ}" stroke-width="6" stroke-linejoin="round"/><path d="M66 30 q8 2 9 12" fill="none" stroke="{AM}" stroke-width="6" stroke-linecap="round"/>',
        "ing": f'<g transform="translate(50 50)"><path d="M-8 -42 H8 L10 -30 L20 -25 L30 -33 L41 -22 L33 -12 L38 -2 V2 L33 12 L41 22 L30 33 L20 25 L10 30 L8 42 H-8 L-10 30 L-20 25 L-30 33 L-41 22 L-33 12 L-38 2 V-2 L-33 -12 L-41 -22 L-30 -33 L-20 -25 L-10 -30Z" fill="{AZ}"/><circle r="15" fill="{BL}"/><circle r="7" fill="{AM}"/></g>',
    }[n]
    return f'<div style="width:{sz}px;height:{sz}px;border-radius:{sz//2}px;background:{bg};display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 8px {AM}"><svg width="{int(sz*.62)}" height="{int(sz*.62)}" viewBox="0 0 100 100" aria-hidden="true">{p}</svg></div>'


def celular(w, contenido, rot=0, x=0, y=0):
    h = int(w * 2)
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;transform:rotate({rot}deg);width:{w}px;height:{h}px;border-radius:{w//6}px;background:{TI};padding:{w//18}px;box-sizing:border-box">'
            f'<div style="width:100%;height:100%;border-radius:{w//8}px;background:{BL};overflow:hidden;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;padding:20px;box-sizing:border-box">{contenido}</div></div>')


def reloj(x, y, sz, hh=7, mm=30, bg=BL, ring=TI):
    import math
    ah, am = math.radians(hh % 12 * 30 + mm / 2 - 90), math.radians(mm * 6 - 90)
    c = 50
    return (f'<svg style="position:absolute;left:{x}px;top:{y}px" width="{sz}" height="{sz}" viewBox="0 0 100 100" aria-hidden="true">'
            f'<circle cx="20" cy="14" r="11" fill="{ring}"/><circle cx="80" cy="14" r="11" fill="{ring}"/>'
            f'<circle cx="50" cy="54" r="42" fill="{bg}" stroke="{ring}" stroke-width="7"/>'
            f'<line x1="{c}" y1="54" x2="{c+22*math.cos(ah):.1f}" y2="{54+22*math.sin(ah):.1f}" stroke="{ring}" stroke-width="7" stroke-linecap="round"/>'
            f'<line x1="{c}" y1="54" x2="{c+32*math.cos(am):.1f}" y2="{54+32*math.sin(am):.1f}" stroke="{CO}" stroke-width="5" stroke-linecap="round"/>'
            f'<circle cx="50" cy="54" r="5" fill="{ring}"/></svg>')


def taza(x, y, sz):
    return (f'<svg style="position:absolute;left:{x}px;top:{y}px" width="{sz}" height="{sz}" viewBox="0 0 100 100" aria-hidden="true">'
            f'<path d="M34 14 q6 8 0 16 M50 10 q6 8 0 16 M66 14 q6 8 0 16" fill="none" stroke="{BL}" stroke-width="4" stroke-linecap="round" opacity=".8"/>'
            f'<path d="M18 36 H74 V70 a18 18 0 0 1-18 18 H36 a18 18 0 0 1-18-18Z" fill="{BL}"/><path d="M74 44 h6 a10 10 0 0 1 0 20 h-6" fill="none" stroke="{BL}" stroke-width="7"/>'
            f'<rect x="18" y="50" width="56" height="10" fill="{CO}"/></svg>')


def personas_fila(n, x, y, col=LI, alto=150, sep=86, ultimo=None):
    out = ""
    for k in range(n):
        c = ultimo if (ultimo and k == n - 1) else col
        out += (f'<div style="position:absolute;left:{x+k*sep}px;top:{y}px;width:70px;height:{alto}px" aria-hidden="true">'
                f'<div style="width:46px;height:46px;border-radius:23px;background:{c};margin:0 auto"></div>'
                f'<div style="width:70px;height:{alto-56}px;border-radius:35px 35px 12px 12px;background:{c};margin-top:10px"></div></div>')
    return out


def hojas_volando(x, y, sz=200, rot=10):
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;transform:rotate({rot}deg)">{hoja(sz,BL,AM)}</div>'
            f'<div style="position:absolute;left:{x+sz*0.35}px;top:{y-sz*0.25}px;transform:rotate({rot+14}deg)">{hoja(int(sz*.8),AC,AM)}</div>'
            + "".join(f'<div style="position:absolute;left:{x-60-k*30}px;top:{y+sz*0.4+k*34}px;width:{120-k*30}px;height:16px;border-radius:8px;background:{AM}"></div>' for k in range(3)))


# ================= 1. CREATIVOS CON FOTO (1080x1080) =================
FOT.update({"b_estresada":"/_blob/d5775a5075a053fee84d30a391654822","b_fila":"/_blob/197a4d743ce5495ef5bf2041b448cede","b_cafe":"/_blob/23203ed59f35a9b4d610201774dc4ce4","b_manos":"/_blob/68897150560d9d3d1208569b83d00deb","b_entrega":"/_blob/1dcb15ffed738caae8f5db8664c83dff"})
FH = 640   # alto de la foto: el texto va en su propia franja, nunca encima de la foto


def foto_ad(img, pos_y, titulo, sub, cta, panel=AZ, txt=BL, extra="", cta_bg=AM):
    return f'''<div style="position:absolute;inset:0;background:{panel}"></div>
<img src="{img}" alt="" style="position:absolute;left:0;top:0;width:1080px;height:{FH}px;object-fit:cover;object-position:50% {pos_y}%">
{extra}
<div style="position:absolute;left:64px;right:64px;top:{FH+40}px;bottom:44px;display:flex;flex-direction:column;justify-content:space-between">
<div><div style="{D};color:{txt};font-size:82px;line-height:82px">{titulo}</div>
<div style="color:{txt};font-size:28px;line-height:38px;margin-top:14px;opacity:.95">{sub}</div></div>
<div style="display:flex;align-items:center;justify-content:space-between">{tag(cta, cta_bg)}<img src="{VELB}" alt="Printo" style="height:62px"></div></div>'''


def chats_card(x, y, w, n=5, rot=3, titulo="Chats"):
    nombres = ["tesis_FINAL_final2.pdf", "deber_mate (1).pdf", "IMG_20261121.jpg", "informe lab corregido.docx", "cedula ambos lados.jpg", "planos_v3_ULTIMO.pdf"]
    filas = "".join(f'<div style="display:flex;gap:12px;align-items:center;padding:10px 0;border-bottom:2px solid {LI}"><div style="width:40px;height:40px;border-radius:20px;background:{LI};flex:none"></div><div style="flex:1;min-width:0"><div style="height:11px;width:{110+(k*37)%90}px;border-radius:6px;background:{GR};opacity:.45"></div><div style="font-size:17px;color:{GR};margin-top:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{nombres[k % len(nombres)]}</div></div><div style="width:30px;height:30px;border-radius:15px;background:{CO};color:{TI};font-size:15px;font-weight:700;display:flex;align-items:center;justify-content:center;flex:none">{(k*7)%9+2}</div></div>' for k in range(n))
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;background:{BL};border-radius:24px;padding:16px 22px;box-sizing:border-box;transform:rotate({rot}deg);box-shadow:0 14px 40px rgba(14,20,51,.28)">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;font-size:20px;font-weight:700;padding-bottom:6px"><span>{titulo}</span><span style="background:{CO};color:{TI};border-radius:12px;padding:2px 10px;font-size:16px">+287</span></div>{filas}</div>')


def burbuja(x, y, txt, lado="izq", rot=0, bg=BL, fg=TI, size=26):
    r = "22px 22px 22px 6px" if lado == "izq" else "22px 22px 6px 22px"
    return f'<div style="position:absolute;left:{x}px;top:{y}px;transform:rotate({rot}deg);background:{bg};color:{fg};border-radius:{r};padding:14px 22px;font-size:{size}px;font-weight:600;box-shadow:0 10px 30px rgba(14,20,51,.25);white-space:nowrap">{txt}</div>'


def pedidos_card(x, y, w, rot=-3):
    filas = "".join(f'<div style="display:flex;align-items:center;gap:14px;padding:10px 0;border-bottom:2px solid {LI}"><div style="{D};font-size:30px;letter-spacing:.1em;color:{AZ}">{c}</div><div style="flex:1;font-size:20px;font-weight:700">{n}</div><div style="padding:4px 12px;border-radius:14px;background:{VE};font-size:15px;font-weight:700">Pagado</div></div>' for c, n in [("4827", "María P."), ("3196", "Luis G."), ("7405", "Ana T.")])
    return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;background:{BL};border-radius:24px;padding:16px 24px;box-sizing:border-box;transform:rotate({rot}deg);box-shadow:0 14px 40px rgba(14,20,51,.28)"><div style="font-size:20px;font-weight:700;padding-bottom:4px">Pedidos de hoy · Printo</div>{filas}</div>'

# --- estudiantes
B["Foto-1-Desde-clase.dc.html"] = ("Foto · Desde clase", 1080, 1080, foto_ad(FOT["clase"], 66, f'Mándalo {resal("desde clase.")}', "Sube tu PDF en un minuto y retíralo en el recreo. Pagas con Deuna.", "Escanea el QR de tu ciber"))
B["Foto-2-Retiro.dc.html"] = ("Foto · Solo pasa y retira", 1080, 1080, foto_ad(FOT["retiro"], 16, f'Solo pasa {resal("y retira.")}', "Muestras tu código en el ciber y te llevas tu pedido impreso y ordenado.", "Pruébalo hoy", panel=TI))
B["Foto-3-Mas-cafe.dc.html"] = ("Foto · Cero fila, más café", 1080, 1080, foto_ad(FOT["amigas"], 88, f'Cero fila. {resal("Más café.")}', "Los minutos que perdías esperando en el ciber, ahora son tuyos.", "Escanea el QR de tu ciber"))
# --- negocios (atacan el caos de WhatsApp)
B["Foto-4-Dueno-ciber.dc.html"] = ("Negocio · Llegan ya pagados", 1080, 1080, foto_ad(FOT["ciber"], 12, f'Tus clientes llegan<br>{resal("ya pagados.")}', "Los pedidos entran por Printo, se imprimen solos y cobras directo en tu Deuna.", "Registra tu ciber gratis", panel=TI))
B["Negocio-1-Bodega-de-PDFs.dc.html"] = ("Negocio · Bodega de PDFs", 1080, 1080, foto_ad(FOT["b_estresada"], 30, f'¿Tu WhatsApp es una {resal("bodega de PDFs?")}', "Con Printo cada pedido llega pagado, ordenado y con nombre. Sin abrir un solo chat.", "Registra tu ciber gratis", panel=TI,
    extra=chats_card(660, 40, 380, 5, 4)))
B["Negocio-2-Hora-pico.dc.html"] = ("Negocio · Hora pico", 1080, 1080, foto_ad(FOT["b_fila"], 35, f'20 clientes, 1 impresora y {resal("300 chats.", CO)}', "Con Printo la fila se ordena sola: llegan pagados y tú solo entregas.", "Pruébalo gratis un mes", panel=AZ))
B["Negocio-3-Cafe.dc.html"] = ("Negocio · Se imprime solo", 1080, 1080, foto_ad(FOT["b_cafe"], 45, f'Se imprime solo.<br>{resal("Tú, a tu café.")}', "Cada pedido sale con su portada: código y nombre del cliente, en orden de llegada.", "Registra tu ciber gratis", panel=TI,
    extra=pedidos_card(40, 40, 440, -3)))
B["Negocio-4-El-PDF-de-Maria.dc.html"] = ("Negocio · ¿Cuál era el PDF de María?", 1080, 1080, foto_ad(FOT["b_manos"], 72, f'¿Cuál era el PDF de María? {resal("Ya no preguntas.")}', "Cada archivo llega pegado a su cliente, su pago y su código.", "Pruébalo gratis un mes", panel=AZ,
    extra=burbuja(60, 40, "Holaa, ¿me imprimes esto? 🙏", "izq", -2) + burbuja(470, 120, "¿Cuál era tu archivo? 😩", "der", 2, AM) + burbuja(90, 200, "📎 tesis_FINAL_final2.pdf", "izq", -1)))
B["Negocio-5-Entrega.dc.html"] = ("Negocio · Entrega rápida", 1080, 1080, foto_ad(FOT["b_entrega"], 40, f'Código, hojas {resal("y listo.")}', "Así se entrega con Printo: sin buscar archivos, sin cobrar en el mostrador.", "Registra tu ciber gratis", panel=TI,
    extra=sticker(400, 40, "4827", "PEDIDO PAGADO", bg=VE, fg=TI, rot=-4, size=50)))
B["Negocio-6-Busqueda.dc.html"] = ("Negocio · Deja de buscar", 1080, 1080, foto_ad(FOT["ciber"], 12, f'Deja de buscar<br>{resal("“tesis_FINAL_final2”")}', "Entre 300 chats ya no se encuentra nada. Con Printo cada pedido llega a tu panel, listo para imprimir.", "Pruébalo gratis un mes", panel=AZ,
    extra=f'<div style="position:absolute;left:40px;top:40px;width:360px;height:66px;border-radius:33px;background:{BL};display:flex;align-items:center;gap:12px;padding:0 22px;box-sizing:border-box;box-shadow:0 10px 30px rgba(14,20,51,.25);font-size:22px;color:{GR}"><svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="{GR}" stroke-width="2.5"/><path d="M16.5 16.5L21 21" stroke="{GR}" stroke-width="2.5" stroke-linecap="round"/></svg>tesis_final…</div>' + burbuja(40, 126, "0 resultados 😵", "izq", -2, CO, TI, 22)))

# ================= 2. NICHOS (1080x1350) =================
FOT.update({"der":"/_blob/00b556c5dd029082373f8eb7096c4575","odo":"/_blob/02b4ca57c9bc177bc0ab3989f5e9082d","ing":"/_blob/6a04f2945b5a2d5c0a1e6abc228f28c8"})
NH = 860   # alto de la foto; el panel de texto empieza debajo (no la tapa)


def nicho(img, pos_y, ic, carrera, titulo, sub, bg=AZ):
    return f'''<div style="position:absolute;inset:0;background:{bg}"></div>
<img src="{img}" alt="" style="position:absolute;left:0;top:0;width:1080px;height:{NH}px;object-fit:cover;object-position:50% {pos_y}%">
<div style="position:absolute;right:64px;top:{NH+34}px;transform:rotate(-8deg)">{icono_nicho(ic, sz=150)}</div>
<div style="position:absolute;left:64px;top:{NH+40}px">{tag("Para estudiantes de " + carrera)}</div>
<div style="position:absolute;left:64px;right:260px;top:{NH+122}px;{D};color:{BL};font-size:62px;line-height:64px">{titulo}</div>
<div style="position:absolute;left:64px;right:300px;bottom:46px;color:{BL};font-size:25px;line-height:34px;opacity:.95">{sub}</div>
<img src="{VELB}" alt="Printo" style="position:absolute;right:64px;bottom:46px;height:58px">'''

B["Nicho-Medicina.dc.html"] = ("Nicho · Medicina", 1080, 1350, nicho(FOT["med"], 66, "med", "Medicina", f'Tus láminas de anatomía {resal("a color,")} sin hacer fila.', "Solo las páginas del atlas que necesitas, retiradas de camino al hospital."))
B["Nicho-Biologia.dc.html"] = ("Nicho · Biología", 1080, 1350, nicho(FOT["bio"], 90, "bio", "Biología", f'Tus diagramas de células, {resal("listos")} antes del lab.', "Guías e informes impresos mientras sigues en el microscopio.", bg=TI))
B["Nicho-Arquitectura.dc.html"] = ("Nicho · Arquitectura", 1080, 1350, nicho(FOT["arq"], 96, "arq", "Arquitectura", f'Tus láminas {resal("listas")} antes de la entrega.', "Cinco noches sin dormir no merecen una hora de fila."))
B["Nicho-Enfermeria.dc.html"] = ("Nicho · Enfermería", 1080, 1350, nicho(FOT["enf"], 30, "enf", "Enfermería", f'Tus guías de práctica, {resal("impresas")} antes del turno.', "Kárdex, PAE y casos clínicos listos para retirar.", bg=TI))
B["Nicho-Derecho.dc.html"] = ("Nicho · Derecho", 1080, 1350, nicho(FOT["der"], 82, "der", "Derecho", f'Tus códigos y sentencias, {resal("subrayables")} hoy mismo.', "Imprime solo los artículos que vas a estudiar, no el código completo."))
B["Nicho-Odontologia.dc.html"] = ("Nicho · Odontología", 1080, 1350, nicho(FOT["odo"], 90, "odo", "Odontología", f'Tus fichas y odontogramas, {resal("listos")} antes de la clínica.', "Atlas dental a color solo en las páginas que lo tienen.", bg=TI))
B["Nicho-Ingenieria.dc.html"] = ("Nicho · Ingeniería", 1080, 1350, nicho(FOT["ing"], 94, "ing", "Ingeniería", f'Tu informe técnico {resal("impreso")} antes de la defensa.', "Gráficos a color, anexos en B/N. Pagas exacto por Deuna."))

# ================= 3. STORYTELLING (carrusel 1080x1350) =================
def cuadro(n, total, bg, txt, cuerpo, ilus, pie=True):
    nav = f'<div style="position:absolute;left:72px;top:64px">{tag(f"{n} / {total}", BL if bg not in (BL, PA) else AC, TI)}</div>'
    sig = f'<div style="position:absolute;right:72px;top:72px;font-size:28px;font-weight:700;color:{txt};opacity:.8">desliza →</div>' if n < total else ""
    logo = f'<img src="{VELB if txt == BL else VEL}" alt="Printo" style="position:absolute;right:72px;bottom:64px;height:64px">' if pie else ""
    return f'<div style="position:absolute;inset:0;background:{bg}"></div>{ilus}{nav}{sig}<div style="position:absolute;left:72px;right:72px;bottom:150px;color:{txt}">{cuerpo}</div>{logo}'

def h(t, c, size=92): return f'<div style="{D};font-size:{size}px;line-height:{size*0.98:.0f}px;color:{c}">{t}</div>'
def p(t, c): return f'<div style="font-size:34px;line-height:46px;margin-top:22px;color:{c}">{t}</div>'

B["Story-Vale-1.dc.html"] = ("Storytelling Vale · 1 Alarma", 1080, 1350, cuadro(1, 4, AC, TI,
    h("7:30 am. Vale se acuerda:", TI) + h(f'{resal("hay que imprimir")} el informe.', AZ) + p("Entrega a las 8:00. Faltan 30 minutos.", TI),
    reloj(330, 170, 420, 7, 30) + chispa(280, 200, 40, AM, 10) + chispa(800, 180, 26, AZ) + chispa(830, 520, 34, CO, 20)))
B["Story-Vale-2.dc.html"] = ("Storytelling Vale · 2 La fila", 1080, 1350, cuadro(2, 4, TI, BL,
    h("Llega al ciber de la esquina:", BL) + h(f'{resal("14 personas", CO)} en fila.', BL) + p("Una sola impresora. Y el señor de adelante imprime su tesis completa.", BL),
    personas_fila(9, 90, 300, "#2A3156", 230, 100, ultimo=AZ) + reloj(820, 150, 160, 7, 45, BL, BL)))
B["Story-Vale-3.dc.html"] = ("Storytelling Vale · 3 El giro", 1080, 1350, cuadro(3, 4, AZ, BL,
    h("Sale de la fila y lo manda", BL) + h(f'{resal("con Printo.")}', BL) + p("Sube el PDF desde el bus, paga con Deuna y recibe su código.", BL),
    celular(300, f'<div style="width:96px;height:96px;border-radius:48px;background:{VE};display:flex;align-items:center;justify-content:center">{check(60, TI, 8)}</div><div style="{D};font-size:40px">¡Pagado!</div><div style="font-size:20px;color:{GR}">Tu código</div><div style="{D};font-size:58px;letter-spacing:.14em;color:{AZ}">4827</div>', rot=-6, x=390, y=110)
    + hojas_volando(150, 260, 150, -12) + chispa(800, 200, 36, AM) + chispa(860, 560, 22, BL)))
B["Story-Vale-4.dc.html"] = ("Storytelling Vale · 4 Final", 1080, 1350, cuadro(4, 4, AM, TI,
    h("8:00 am. Muestra su código,", TI) + h("retira y le sobra tiempo", TI) + h(f'<span style="color:{AZ}">hasta para el café.</span>', TI) + p("Imprime sin fila. Escanea el QR en tu ciber.", TI),
    taza(560, 150, 380) + f'<div style="position:absolute;left:150px;top:220px;transform:rotate(-10deg)">{hoja(260, BL, AZ)}</div>' + chispa(140, 180, 34, AZ) + chispa(500, 140, 22, TI) + chispa(960, 520, 30, BL)))

B["Story-Ciber-1.dc.html"] = ("Storytelling ciber · 1 El lunes", 1080, 1350, cuadro(1, 3, TI, BL,
    h("Lunes, 7:30 am. Don Carlos tiene:", BL) + h(f'1 impresora, 20 clientes y {resal("200 chats", CO)}.', BL) + p("Cada uno con un PDF distinto y una prisa distinta.", BL),
    personas_fila(7, 120, 280, "#2A3156", 210, 110) + "".join(f'<div style="position:absolute;left:{600+k*60}px;top:{150+k*70}px;width:300px;height:56px;border-radius:28px;background:{BL};transform:rotate({-8+k*5}deg);display:flex;align-items:center;padding-left:24px;font-size:24px;font-weight:700;color:{TI}">📎 tarea_final{k+1}.pdf</div>' for k in range(4))))
B["Story-Ciber-2.dc.html"] = ("Storytelling ciber · 2 Printo", 1080, 1350, cuadro(2, 3, PA, TI,
    h("Prueba Printo:", TI) + h(f'los pedidos llegan {resal("pagados y en orden.")}', AZ) + p("Cada hoja sale sola, con una portada que dice el código y el nombre del cliente.", TI),
    "".join(f'<div style="position:absolute;left:{140+k*40}px;top:{150+k*90}px;width:720px;height:110px;border-radius:22px;background:{BL};box-shadow:0 0 0 3px {LI};display:flex;align-items:center;gap:24px;padding:0 30px;box-sizing:border-box"><div style="{D};font-size:48px;letter-spacing:.12em;color:{AZ}">{c}</div><div style="flex:1;font-size:26px;font-weight:700">{n}</div><div style="height:46px;padding:0 18px;border-radius:23px;background:{VE};display:flex;align-items:center;font-size:20px;font-weight:700">Pagado</div></div>' for k, (c, n) in enumerate([("4827", "María P."), ("3196", "Luis G."), ("7405", "Ana T.")])) + chispa(900, 130, 30, AM)))
B["Story-Ciber-3.dc.html"] = ("Storytelling ciber · 3 Final", 1080, 1350, cuadro(3, 3, AZ, BL,
    h("Ahora atiende la fila…", BL) + h(f'{resal("que ya no existe.")}', BL) + p("Más clientes en hora pico y la plata llega antes de imprimir. Regístrate gratis.", BL),
    personas_fila(1, 470, 230, AM, 260, 0) + chispa(380, 230, 40, AM) + chispa(640, 200, 28, BL) + chispa(700, 430, 22, AM, 15)))
