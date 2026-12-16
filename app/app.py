"""
Impresora de la fiesta - servidor local
Invitados: escanean el QR -> suben hasta 2 fotos -> recortan/zoom -> eligen marco -> se imprime solo.
Admin: http://localhost:8000/admin?pin=1234
"""
import contextvars, functools, io, json, math, os, secrets, socket, sys, threading, time, traceback, urllib.request, uuid
from pathlib import Path

import random, re, subprocess, shutil
from collections import defaultdict
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from PIL import Image, ImageDraw, ImageFont, ImageOps

# ----------------------------------------------------------------- CONFIG
CONFIG = {
    "pin_admin": "1234",
    "seg_por_hoja": 100,        # lo que tarda la L395 en una hoja A4 foto (medirlo y ajustar)
    "espera_completar": 90,     # seg. que espera para juntar fotos y no gastar hoja a medias
    "max_fotos": 2,             # fotos por envío
    "impresora": None,          # None = impresora predeterminada de Windows
    "pausado": False,
    "admin_remoto": True,       # permite abrir el panel desde otra red (por el enlace del QR + /admin) con la clave remota
    "clave_remota": "",         # clave para entrar al panel desde internet (si está vacía se genera una sola vez y se guarda)
    "ntfy": "",                 # opcional: nombre secreto de tema de ntfy.sh para recibir alertas en tu celular (app ntfy)
    "errores_para_pausar": 1,   # fallos seguidos al ENVIAR a la impresora antes de pausar la cola sola
    "demo": False,              # modo demostración: arma la hoja y la muestra, pero NO imprime
    "texto_pie": "Fotoro · Evento de ejemplo",
    "margen_mm": 3,             # margen blanco en los bordes del A4 (la L395 no imprime los primeros ~3 mm; con "sin márgenes" del driver pon 0)
    "copias_tira": 3,           # cuántas copias de cada tira salen en la hoja A4 (1 a 3)
    "evento": "Evento de ejemplo",
    "categoria_activa": "demo",                     # evento activo: solo una categoría de marcos a la vez (se cambia en el panel)
    "marcos_off": [],                                # marcos ocultos para los invitados (se cambian en el panel)
    "formatos": {"h": True, "v": True, "t": True, "c": True, "d": True, "f": True, "g": True, "e": True,
                 "a5t": True, "a5s": True, "a5d": True, "a5f": True, "a5c": True, "a5h": True, "a5v": True},
    "tamanos": {"A4": True, "A5": True},   # tamaños de hoja disponibles para los invitados: A4 (hoja entera) y/o A5 (media hoja: salen 2 A5 por cada A4, se cortan por la mitad)
    "a5_modo": "directo",       # "directo" = cada pedido A5 sale solo en papel A5 (cargar A5 en la bandeja); "pareja" = 2 A5 por cada A4 (se corta a mano)
    "espera_pareja_seg": 20,   # un pedido A5 espera hasta tantos segundos a que llegue otro A5 para imprimir los 2 en la misma hoja A4 (0 = no espera)   # formatos de hoja disponibles para los invitados (se cambian en el panel)
}
# evento.json (opcional, junto a app.py) cambia el nombre del evento, el PIN y los nombres de los marcos sin tocar el código:
# {"evento": "Boda de Ana y Luis", "pin_admin": "4321", "nombres": {"rosas": "Rosas doradas"}, "orden": ["rosas"]}
try:
    _ev = json.loads((Path(__file__).resolve().parent / "evento.json").read_text("utf-8"))
    if isinstance(_ev.get("tamanos"), dict):
        CONFIG["tamanos"].update({k: bool(v) for k, v in _ev["tamanos"].items() if k in ("A4", "A5")})
    for _k in ("a5_modo", "espera_pareja_seg", "evento", "pin_admin", "texto_pie", "copias_tira", "margen_mm", "clave_remota", "ntfy", "admin_remoto", "errores_para_pausar"):
        if _k in _ev:
            CONFIG[_k] = _ev[_k]
except FileNotFoundError:
    _ev = {}
except Exception as _e:
    print("evento.json con error, se ignora:", _e)
    _ev = {}
AJUSTES = Path(__file__).resolve().parent / "ajustes.json"
try:   # lo que se activa/desactiva en el panel se recuerda aunque reinicies el programa
    _aj = json.loads(AJUSTES.read_text("utf-8"))
    if isinstance(_aj.get("formatos"), dict):
        CONFIG["formatos"].update({k: bool(v) for k, v in _aj["formatos"].items() if k in ("h", "v", "t", "c", "d", "f", "g", "e", "a5t", "a5s", "a5d", "a5f", "a5c", "a5h", "a5v")})
    if isinstance(_aj.get("tamanos"), dict):
        CONFIG["tamanos"].update({k: bool(v) for k, v in _aj["tamanos"].items() if k in ("A4", "A5")})
    if _aj.get("categoria_activa"):
        CONFIG["categoria_activa"] = str(_aj["categoria_activa"])
    if isinstance(_aj.get("marcos_off"), list):
        CONFIG["marcos_off"] = [str(x) for x in _aj["marcos_off"]]
    if _aj.get("clave_remota"):          # la que pusiste desde el panel manda
        CONFIG["clave_remota"] = str(_aj["clave_remota"])
except Exception:
    pass
if _ev.get("categoria_activa"):          # evento.json manda: el evento arranca con SUS marcos aunque ajustes.json diga otra cosa
    CONFIG["categoria_activa"] = str(_ev["categoria_activa"])


def guardar_ajustes():
    try:
        AJUSTES.write_text(json.dumps({"formatos": CONFIG["formatos"], "tamanos": CONFIG["tamanos"], "marcos_off": CONFIG["marcos_off"], "categoria_activa": CONFIG["categoria_activa"], "clave_remota": CONFIG["clave_remota"]}), "utf-8")
    except Exception as e:
        print("No se pudo guardar ajustes:", e)


if not CONFIG["clave_remota"]:      # clave remota propia de esta instalación (se crea una vez y se recuerda)
    CONFIG["clave_remota"] = "".join(secrets.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(8))
    guardar_ajustes()


# CATEGORÍAS = eventos distintos, cada uno con sus marcos. Un marco es de la categoría que dice su prefijo
# (boda-clasico → "boda", definida en evento.json "categorias"); los demás son de "demo". "ninguno" (sin marco) sirve en todas. Solo una categoría está activa.
CATEGORIAS = {
    "demo": {"nombre": "Evento de ejemplo", "icono": "🎉", "evento": "Evento de ejemplo", "pie": "Fotoro · Evento de ejemplo"},
}
for _id, _c in (_ev.get("categorias") or {}).items():
    CATEGORIAS.setdefault(_id, {"nombre": _id, "icono": "🎉", "evento": _id, "pie": _id}).update(_c)


def categoria_de(mid):
    if mid == "ninguno":
        return None
    p = mid.split("-")[0]
    return p if p in CATEGORIAS else "demo"


def aplicar_categoria():
    if CONFIG["categoria_activa"] not in CATEGORIAS:
        CONFIG["categoria_activa"] = "demo"
    c = CATEGORIAS[CONFIG["categoria_activa"]]
    CONFIG["evento"], CONFIG["texto_pie"] = c["evento"], c["pie"]


aplicar_categoria()
PUERTO = 8000

BASE = Path(__file__).resolve().parent
DATA = BASE / "fotos_fiesta"
FOTOS = DATA / "fotos"        # cada foto ya con marco (para el álbum)
ORIG = DATA / "originales"    # recorte sin marco
PAGINAS = DATA / "paginas"    # hojas A4 tal como se imprimieron
MARCOS = BASE / "marcos"
COLA_JSON = DATA / "cola.json"
for d in (FOTOS, ORIG, PAGINAS, MARCOS):
    d.mkdir(parents=True, exist_ok=True)

A4 = (2480, 3508)                       # 300 dpi
# La foto con su marco llena TODA la hoja A4 (menos el margen): 2 fotos en horizontal (media hoja cada una) o 3 en vertical (un tercio cada una).
MARGEN = int(round(float(CONFIG["margen_mm"]) * 300 / 25.4))
_AW, _AH = A4[0] - 2 * MARGEN, A4[1] - 2 * MARGEN
_CW, _HH = _AW // 3, _AH // 2
# Combos: varios formatos distintos en UN A4 para recortar. Cada celda: (tipo de marco, x0,y0,x1,y1, ¿es tira?)
COMBOS = {
    "c": [("h", 0, 0, _AW, _HH)] + [("v", k * _CW, _HH, (k + 1) * _CW if k < 2 else _AW, _AH) for k in range(3)],
    "d": [("t", 0, 0, _CW, _AH), ("v", _CW, 0, _AW, _AH)],
    "f": [("t", 0, 0, _CW, _AH)] + [("h", _CW, k * _AH // 3, _AW, (k + 1) * _AH // 3) for k in range(3)],
    # g: 5 fotos horizontales (2 arriba, 1 ancha en medio, 2 abajo); cada una con un marco DISTINTO y al azar
    "g": [("h", 0, 0, _AW // 2, 1000), ("h", _AW // 2, 0, _AW, 1000), ("h", 0, 1000, _AW, 2438),
          ("h", 0, 2438, _AW // 2, _AH), ("h", _AW // 2, 2438, _AW, _AH)],
}
# e: hoja HORIZONTAL con 5 tiras verticales (3 fotos cada una = 15 fotos), cada tira con un marco distinto al azar
_EW = _AH // 5            # ancho de cada franja de la hoja horizontal
_TW = round(_AW * 780 / 3300)   # ancho de la tira conservando su proporción
COMBOS["e"] = [("t", k * _EW + (_EW - _TW) // 2, 0, k * _EW + (_EW - _TW) // 2 + _TW, _AW) for k in range(5)]
AREAS = {"e": (_AH, _AW)}                                            # tamaño (ancho, alto) de la hoja si no es el vertical normal
# ---- Formato A5 (media hoja): cada pedido A5 es una página de 148,5 x 210 mm; en la impresora salen 2 A5 en una hoja A4 y se cortan por la mitad
A5 = (1754, 2480)
_BW, _BH = A5[0] - 2 * MARGEN, A5[1] - 2 * MARGEN
_BC = _BW // 3
COMBOS.update({
    "a5s": [("t", k * _BC, 0, (k + 1) * _BC if k < 2 else _BW, _BH) for k in range(3)],                       # 3 tiras distintas (9 fotos)
    "a5d": [("t", 0, 0, _BC, _BH), ("v", _BC, 0, _BW, _BH)],                                                 # tira + 1 grande vertical
    "a5f": [("t", 0, 0, _BC, _BH)] + [("h", _BC, k * _BH // 3, _BW, (k + 1) * _BH // 3) for k in range(3)],  # tira + 3 horizontales
    "a5c": [("h", 0, 0, _BW, _BH // 2)] + [("v", k * _BC, _BH // 2, (k + 1) * _BC if k < 2 else _BW, _BH) for k in range(3)],   # 1 grande + 3 verticales
    "a5h": [("h", 0, 0, _BW, _BH // 2), ("h", 0, _BH // 2, _BW, _BH)],                                       # 2 horizontales
    "a5v": [("v", 0, 0, _BW // 2, _BH), ("v", _BW // 2, 0, _BW, _BH)],                                       # 2 verticales altas
})
for _k in ("a5s", "a5d", "a5f", "a5c", "a5h", "a5v"):
    AREAS[_k] = (_BW, _BH)
TIPOS_TODOS = ("h", "v", "t", "c", "d", "f", "g", "e", "a5t", "a5s", "a5d", "a5f", "a5c", "a5h", "a5v")
TIPO_TAM = {t: ("A5" if t.startswith("a5") else "A4") for t in TIPOS_TODOS}
RAW = ("t", "c", "d", "f", "g", "e", "a5t", "a5s", "a5d", "a5f", "a5c", "a5h", "a5v")   # formatos en que la foto se manda sin marco (el marco se pone al armar la hoja)
SLOT = {"h": (_AW, _AH // 2), "v": (_AH // 3, _AW), "t": (700, 875), "c": (_AW, _HH), "d": (_CW, _AH), "f": (_CW, _AH), "g": (_AW // 2, 1000), "e": (700, 720),
        "a5t": (700, 720), "a5s": (700, 720), "a5d": (_BC, _BH), "a5f": (_BC, _BH), "a5c": (_BW, _BH // 2), "a5h": (_BW, _BH // 2), "a5v": (_BW // 2, _BH)}
CAP = {"h": 2, "v": 3, "t": 3, "c": 4, "d": 4, "f": 6, "g": 5, "e": 15, "a5t": 3, "a5s": 9, "a5d": 4, "a5f": 6, "a5c": 4, "a5h": 2, "a5v": 2}
TIPOS_MARCO = {"c": ("h", "v"), "d": ("t", "v"), "f": ("t", "h"), "g": ("h",), "e": ("t",),
               "a5t": ("t",), "a5s": ("t",), "a5d": ("t", "v"), "a5f": ("t", "h"), "a5c": ("h", "v"), "a5h": ("h",), "a5v": ("v",)}                    # qué archivos de marco necesita cada formato (los demás: el suyo)
TIRA = (780, 3300)                      # tira tipo photobooth: 6,6 x 27,9 cm a 300 dpi (3 caben en un A4)
VENTANAS_TIRA_STD = [(40, 40, 740, 915), (40, 955, 740, 1830), (40, 1870, 740, 2745)]   # 3 huecos 4:5

ES_WINDOWS = sys.platform.startswith("win")
try:
    import win32print, win32ui, win32gui, win32con  # noqa
    from PIL import ImageWin
    PUEDE_IMPRIMIR = True
except Exception:
    PUEDE_IMPRIMIR = False

lock = threading.Lock()
cola = []   # items: id, pedido, nombre, tipo, marco, estado, t, hoja


def guardar_cola():
    try:
        COLA_JSON.write_text(json.dumps(cola, ensure_ascii=False, indent=1), "utf-8")
    except Exception as e:
        print("No se pudo guardar cola:", e)


def cargar_cola():
    global cola
    if COLA_JSON.exists():
        try:
            cola = json.loads(COLA_JSON.read_text("utf-8"))
            for it in cola:  # lo que quedó a medias vuelve a la cola
                if it["estado"] == "imprimiendo":
                    it["estado"] = "en_cola"
        except Exception:
            cola = []


# ----------------------------------------------------------------- FUENTES
def fuente(tam):
    for f in ("C:/Windows/Fonts/georgia.ttf", "C:/Windows/Fonts/arial.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default()


# ----------------------------------------------------------------- MARCOS (esqueletos)
# MARCOS: se cargan SOLOS desde la carpeta /marcos. Cada archivo se llama  <id>_<formato>.png
#   _h = foto horizontal (2280x1282)   _v = foto vertical (1062x1888)   _t = tira de 3 fotos (780x3300)
# El hueco donde va la foto debe ser TRANSPARENTE. Nombre visible: evento.json "nombres", o el id.
NOMBRES_BASE = {"ninguno": "Sin marco", "demo-confeti": "Confeti", "demo-noche": "Noche", "demo-minimal": "Minimal"}


def cargar_marcos():
    tipos = {}
    for f in sorted(MARCOS.glob("*_[hvt].png")):
        mid, t = f.stem.rsplit("_", 1)
        if re.fullmatch(r"[A-Za-z0-9-]{1,40}", mid):
            tipos.setdefault(mid, set()).add(t)
    tipos.setdefault("ninguno", set()).update({"h", "v", "t"})
    nombres = {**NOMBRES_BASE, **(_ev.get("nombres") or {})}
    orden = [m for m in (_ev.get("orden") or []) if m in tipos] + sorted(m for m in tipos if m not in (_ev.get("orden") or []) and m != "ninguno") + ["ninguno"]
    return [{"id": m, "nombre": nombres.get(m) or m.replace("-", " ").capitalize(), "tipos": sorted(tipos[m]), "cat": categoria_de(m)} for m in orden]


def generar_marco(mid, tipo):
    if tipo == "t":
        return generar_tira(mid)
    w, h = SLOT[tipo]
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if mid == "ninguno":
        return im
    b = int(min(w, h) * 0.045)
    pie = int(min(w, h) * 0.11)
    if mid == "simple":
        d.rectangle([0, 0, w, h], fill=(255, 255, 255, 255))
        d.rectangle([b, b, w - b, h - b], fill=(0, 0, 0, 0))
        return im
    color = (201, 162, 74, 255) if mid == "clasico" else (214, 70, 120, 255)
    d.rectangle([0, 0, w, h], fill=(255, 252, 245, 255))
    d.rectangle([b, b, w - b, h - b - pie], fill=(0, 0, 0, 0))
    d.rectangle([b // 2, b // 2, w - b // 2, h - b // 2], outline=color, width=max(4, b // 6))
    if mid == "fiesta":
        import random
        rnd = random.Random(7)
        cols = [(214, 70, 120), (66, 165, 220), (250, 190, 40), (90, 190, 120)]
        for _ in range(60):
            x, y = rnd.randint(0, w), rnd.randint(0, h)
            if b < x < w - b and b < y < h - b - pie:
                continue
            r = rnd.randint(6, 18)
            d.ellipse([x - r, y - r, x + r, y + r], fill=cols[rnd.randrange(4)] + (255,))
    f = fuente(int(pie * 0.42))
    txt = CONFIG["texto_pie"] if tipo == "h" else CONFIG["texto_pie"]
    tw = d.textlength(txt, font=f)
    d.text(((w - tw) / 2, h - b - pie * 0.78), txt, font=f, fill=color)
    return im


def generar_tira(mid):
    """Tira base (si no hay PNG): fondo blanco, 3 huecos y el nombre del evento abajo."""
    im = Image.new("RGBA", TIRA, (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    for x0, y0, x1, y1 in VENTANAS_TIRA_STD:
        d.rectangle([x0, y0, x1, y1], fill=(0, 0, 0, 0))
    f = fuente(54)
    for i, txt in enumerate([CONFIG["evento"], time.strftime("%d · %m · %Y")]):
        tw = d.textlength(txt, font=f if i == 0 else fuente(40))
        d.text(((TIRA[0] - tw) / 2, 2860 + i * 110), txt, font=f if i == 0 else fuente(40), fill=(60, 60, 60))
    return im


def ruta_marco(mid, tipo):
    p = MARCOS / f"{mid}_{tipo}.png"
    if not p.exists():
        generar_marco(mid, tipo).save(p)
    return p


def adaptar_marco(im, dest):
    """Lleva un marco de otra proporción al tamaño de la hoja SIN deformar los adornos: lo escala y agrega el espacio que falta
    repitiendo (en espejo) una franja del borde en el centro de la ventana de la foto."""
    import numpy as np
    W, H = dest
    w0, h0 = im.size
    if abs((w0 / h0) / (W / H) - 1) < 0.03:
        return im.resize(dest, Image.LANCZOS)
    a = np.array(im)
    ys, xs = np.where(a[:, :, 3] < 10)
    if not len(ys):
        return im.resize(dest, Image.LANCZOS)
    eje = 0 if W / H < w0 / h0 else 1          # 0: hay que agregar alto · 1: hay que agregar ancho
    sc = W / w0 if eje == 0 else H / h0
    big = np.array(im.resize((round(w0 * sc), round(h0 * sc)), Image.LANCZOS))
    if eje == 0:
        c0, c1, final = ys.min() * sc, ys.max() * sc, H
    else:
        big = big.transpose(1, 0, 2)
        c0, c1, final = xs.min() * sc, xs.max() * sc, W
    extra = final - big.shape[0]
    if extra > 0:
        c = int((c0 + c1) / 2)
        k = max(8, min(90, int((c1 - c0) / 4), c))
        S = big[c - k:c]
        piezas, n, vuelta = [], 0, True
        while n < extra:
            piezas.append(S[::-1] if vuelta else S)
            n += k
            vuelta = not vuelta
        big = np.concatenate([big[:c], np.concatenate(piezas, 0)[:extra], big[c:]], 0)
    if eje == 1:
        big = big.transpose(1, 0, 2)
    out = Image.fromarray(np.ascontiguousarray(big), "RGBA")
    return out if out.size == dest else out.resize(dest, Image.LANCZOS)


@functools.lru_cache(maxsize=10)
def _marco_cache(mid, tipo, mtime, dest):
    im = Image.open(MARCOS / f"{mid}_{tipo}.png").convert("RGBA")
    return adaptar_marco(im, dest) if tipo != "t" else im.resize(dest, Image.LANCZOS)


def imagen_marco(mid, tipo):
    p = ruta_marco(mid, tipo)
    return _marco_cache(mid, tipo, p.stat().st_mtime_ns, TIRA if tipo == "t" else SLOT[tipo])


_PNG_MARCO = {}


def png_marco(mid, tipo):
    p = ruta_marco(mid, tipo)
    k = (mid, tipo, p.stat().st_mtime_ns, SLOT[tipo])
    if k not in _PNG_MARCO:
        if len(_PNG_MARCO) > 40:
            _PNG_MARCO.clear()
        b = io.BytesIO()
        imagen_marco(mid, tipo).save(b, "PNG")
        _PNG_MARCO[k] = b.getvalue()
    return _PNG_MARCO[k]


_MINI = {}


def miniatura(mid, tipo, lado=420):
    p = ruta_marco(mid, tipo)
    k = (mid, tipo, p.stat().st_mtime_ns, SLOT[tipo], lado)
    if k not in _MINI:
        if len(_MINI) > 150:
            _MINI.clear()
        im = imagen_marco(mid, tipo).copy()
        im.thumbnail((lado, lado), Image.LANCZOS)
        b = io.BytesIO()
        im.save(b, "PNG")
        _MINI[k] = b.getvalue()
    return _MINI[k]


for _t in ("h", "v", "t"):
    ruta_marco("ninguno", _t)
MARCOS_DEF = cargar_marcos()


def en_categoria(m):
    return m["cat"] is None or m["cat"] == CONFIG["categoria_activa"]


def marco_visible(mid, t, off=None):
    off = CONFIG["marcos_off"] if off is None else off
    return mid not in off and f"{mid}_{t}" not in off


def _marcos_azar(tipo, lista, n, validos):
    """Un marco distinto por foto (g) o por tira de 3 fotos (e). Usa los que mandó el invitado si valen; si no, al azar sin repetir."""
    paso = 3 if tipo == "e" else 1
    grupos = -(-n // paso)
    por = [lista[k * paso] for k in range(grupos) if k * paso < len(lista)] if isinstance(lista, list) else []
    if len(por) == grupos and all(m in validos for m in por) and len(set(por)) == len(por):
        elegidos = por
    else:
        pool = [x for x in validos if x != "ninguno"] or list(validos)
        random.shuffle(pool)
        elegidos = [pool[k % len(pool)] for k in range(grupos)]
    return [elegidos[i // paso] for i in range(n)]


def marcos_activos():
    """Marcos que ven los invitados: cada marco puede ocultarse por formato (ej. 'casares_t' = solo la tira)."""
    res = []
    for m in MARCOS_DEF:
        if not en_categoria(m):
            continue
        t = [x for x in m["tipos"] if marco_visible(m["id"], x)]
        if t:
            res.append({**m, "tipos": t})
    return res


def formatos_sin_marco(formatos, off):
    def ok(t, m):
        return all(marco_visible(m["id"], x, off) and x in m["tipos"] for x in TIPOS_MARCO.get(t, (t,)))
    return [t for t, activo in formatos.items() if activo and not any(en_categoria(m) and ok(t, m) for m in MARCOS_DEF)]


def ventanas_tira(mid):
    """Los 3 huecos transparentes de una tira (de arriba a abajo)."""
    k = (mid, "t*")
    if k not in VENTANAS:
        a = Image.open(ruta_marco(mid, "t")).convert("RGBA").resize(TIRA).getchannel("A")
        hueco = a.point(lambda v: 255 if v < 128 else 0)
        filas = [hueco.crop((0, y, TIRA[0], y + 1)).getbbox() is not None for y in range(TIRA[1])]
        bandas, y = [], 0
        while y < TIRA[1]:
            if filas[y]:
                y0 = y
                while y < TIRA[1] and filas[y]:
                    y += 1
                if y - y0 > 80:
                    bb = hueco.crop((0, y0, TIRA[0], y)).getbbox()
                    bandas.append((bb[0], y0 + bb[1], bb[2], y0 + bb[3]))
            y += 1
        VENTANAS[k] = [list(b) for b in bandas[:3]] if len(bandas) >= 3 else [list(v) for v in VENTANAS_TIRA_STD]
    return VENTANAS[k]


VENTANAS = {}


# ----------------------------------------------------------------- COMPOSICIÓN
def aplicar_marco(foto, mid, tipo):
    w, h = SLOT[tipo]
    base = ImageOps.fit(foto.convert("RGB"), (w, h), Image.LANCZOS)
    marco = imagen_marco(mid, tipo)
    base = base.convert("RGBA")
    base.alpha_composite(marco)
    return base.convert("RGB")


def armar_tira(items):
    mid = items[0]["marco"]
    tira = Image.new("RGB", TIRA, "white")
    for it, (x0, y0, x1, y1) in zip(items, ventanas_tira(mid)):
        foto = it["img"] if "img" in it else Image.open(FOTOS / f"{it['id']}.jpg")
        tira.paste(ImageOps.fit(foto, (x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))
    marco = Image.open(ruta_marco(mid, "t")).convert("RGBA").resize(TIRA)
    tira = tira.convert("RGBA"); tira.alpha_composite(marco)
    return tira.convert("RGB")


def _marcas(d, puntos, horizontal, color=(170, 170, 170)):
    """Rayitas de corte en el margen blanco (no tocan la foto)."""
    L = max(10, MARGEN - 6)
    for x, y in puntos:
        if horizontal:
            d.line([x - L // 2, y, x + L // 2, y], fill=color, width=2)
        else:
            d.line([x, y - L // 2, x, y + L // 2], fill=color, width=2)


def _guia(d, x0, y0, x1, y1):
    """Guía de corte finísima (1 px = 0,08 mm) sobre la línea donde pasa la guillotina."""
    d.line([x0, y0, x1, y1], fill=(120, 120, 120), width=1)


def _abrir_foto(fid):
    """La foto original; si no está (p. ej. un pedido reimpreso de una versión anterior), usa la copia de la cola."""
    for d in (ORIG, FOTOS):
        if (d / f"{fid}.jpg").exists():
            return Image.open(d / f"{fid}.jpg")
    base = fid.split("_r")[0]
    for d in (ORIG, FOTOS):
        if (d / f"{base}.jpg").exists():
            return Image.open(d / f"{base}.jpg")
    raise FileNotFoundError(f"no se encontró la foto {fid}")


def armar_hoja(items, tipo):
    """Hoja A4 aprovechada al 100% (menos el margen): el marco llega hasta los bordes."""
    m = MARGEN
    f = fuente(max(18, min(26, m * 2 // 3)))
    nombre = items[0]["nombre"][:40]
    if tipo == "t":   # 3 tiras pegadas ocupan todo el A4: se cortan con 2 tajos de guillotina
        hoja = Image.new("RGB", A4, "white")
        cw, ch = _AW // 3, _AH
        tira = armar_tira(items).resize((cw, ch), Image.LANCZOS)
        n = max(1, min(3, int(CONFIG.get("copias_tira") or 3)))
        x0 = m + (_AW - n * cw) // 2
        d = ImageDraw.Draw(hoja)
        for k in range(n):
            hoja.paste(tira, (x0 + k * cw, m))
        for k in range(n + 1):
            x = x0 + k * cw
            _marcas(d, [(x, m // 2), (x, A4[1] - m // 2)], False)
            if 0 < k < n:
                _guia(d, x, m, x, m + _AH)
        d.text((A4[0] - m, A4[1] - m + 4), nombre, font=f, fill=(95, 95, 95), anchor="ra")
        return hoja
    if tipo == "a5t":   # A5 con 3 copias de la misma tira (3 fotos): se corta con 2 tajos
        hoja = Image.new("RGB", A5, "white")
        cw, ch = _BW // 3, _BH
        tira = armar_tira(items).resize((cw, ch), Image.LANCZOS)
        n = max(1, min(3, int(CONFIG.get("copias_tira") or 3)))
        x0 = m + (_BW - n * cw) // 2
        d = ImageDraw.Draw(hoja)
        for k in range(n):
            hoja.paste(tira, (x0 + k * cw, m))
        for k in range(n + 1):
            x = x0 + k * cw
            _marcas(d, [(x, m // 2), (x, A5[1] - m // 2)], False)
            if 0 < k < n:
                _guia(d, x, m, x, m + _BH)
        d.text((A5[0] - m, A5[1] - m + 4), nombre, font=f, fill=(95, 95, 95), anchor="ra")
        return hoja
    if tipo == "e":      # hoja horizontal con 5 tiras de 3 fotos (se gira al imprimir, como la vertical)
        hoja = Image.new("RGB", (A4[1], A4[0]), "white")
        d = ImageDraw.Draw(hoja)
        for k, (ft, x0, y0, x1, y1) in enumerate(COMBOS["e"]):
            grupo = list(items[k * 3:(k + 1) * 3])
            if not grupo:
                continue
            hoja.paste(armar_tira(grupo).resize((x1 - x0, y1 - y0), Image.LANCZOS), (m + x0, m + y0))
        _marcas(d, [(m + k * _EW, y) for k in range(1, 5) for y in (m // 2, A4[0] - m // 2)], False)
        for k in range(1, 5):
            _guia(d, m + k * _EW, m, m + k * _EW, m + _AW)
        d.text((m, A4[0] - m + 4), nombre, font=f, fill=(95, 95, 95))
        return hoja.rotate(90, expand=True)
    if tipo in COMBOS:   # combo: varios formatos en un A4, cada foto distinta
        a5 = TIPO_TAM.get(tipo) == "A5"
        pw, ph = A5 if a5 else A4
        aw, ah = (_BW, _BH) if a5 else (_AW, _AH)
        hoja = Image.new("RGB", (pw, ph), "white")
        d = ImageDraw.Draw(hoja)
        mid = items[0]["marco"]
        fs = list(items)
        for ft, x0, y0, x1, y1 in COMBOS[tipo]:
            w, h = x1 - x0, y1 - y0
            if ft == "t":
                if not fs:
                    continue                      # tira sin fotos: no se imprime
                celda = armar_tira(fs[:3]).resize((w, h), Image.LANCZOS)
                fs = fs[3:]
            else:
                if not fs:
                    continue
                it = fs.pop(0)
                foto = (it["img"] if "img" in it else _abrir_foto(it["id"])).convert("RGB")
                mid_c = it.get("marco", mid) if tipo == "g" else mid     # en el combo g cada foto trae su propio marco
                if not (MARCOS / f"{mid_c}_{ft}.png").exists():
                    mid_c = mid
                marco = _marco_cache(mid_c, ft, (MARCOS / f"{mid_c}_{ft}.png").stat().st_mtime_ns, (w, h))
                ven = marco.getchannel("A").point(lambda v: 255 if v < 128 else 0).getbbox() or (0, 0, w, h)
                celda = Image.new("RGBA", (w, h), "white")
                celda.paste(ImageOps.fit(foto, (ven[2] - ven[0], ven[3] - ven[1]), Image.LANCZOS), (ven[0], ven[1]))
                celda.alpha_composite(marco)
                celda = celda.convert("RGB")
            hoja.paste(celda, (m + x0, m + y0))
        xs = sorted({c[1] for c in COMBOS[tipo]} | {c[3] for c in COMBOS[tipo]} - {aw})
        ys = sorted({c[2] for c in COMBOS[tipo]} | {c[4] for c in COMBOS[tipo]} - {ah})
        _marcas(d, [(m + x, y) for x in xs if x for y in (m // 2, ph - m // 2)], False)
        _marcas(d, [(x, m + y) for y in ys if y for x in (m // 2, pw - m // 2)], True)
        for ft, x0, y0, x1, y1 in COMBOS[tipo]:
            if x0 > 0:
                _guia(d, m + x0, m + y0, m + x0, m + y1)
            if x1 < aw:
                _guia(d, m + x1, m + y0, m + x1, m + y1)
            if y0 > 0:
                _guia(d, m + x0, m + y0, m + x1, m + y0)
            if y1 < ah:
                _guia(d, m + x0, m + y1, m + x1, m + y1)
        d.text((pw - m, ph - m + 4), nombre, font=f, fill=(95, 95, 95), anchor="ra")
        return hoja
    if tipo == "h":   # 2 fotos horizontales: mitad de hoja cada una
        hoja = Image.new("RGB", A4, "white")
        sw, sh = SLOT["h"]
        pos = [(m, m + i * sh) for i in range(2)]
        d = ImageDraw.Draw(hoja)
        _marcas(d, [(m // 2, m + sh), (A4[0] - m // 2, m + sh)], True)
        d.text((A4[0] - m, A4[1] - m + 4), nombre, font=f, fill=(95, 95, 95), anchor="ra")
    else:             # 3 fotos verticales en fila: un tercio de hoja cada una (se gira al imprimir)
        hoja = Image.new("RGB", (A4[1], A4[0]), "white")
        sw, sh = SLOT["v"]
        pos = [(m + i * sw, m) for i in range(3)]
        d = ImageDraw.Draw(hoja)
        _marcas(d, [(m + i * sw, m // 2) for i in (1, 2)] + [(m + i * sw, A4[0] - m // 2) for i in (1, 2)], False)
        d.text((m, A4[0] - m + 4), nombre, font=f, fill=(95, 95, 95))
    for it, (x, y) in zip(items, pos):
        hoja.paste(Image.open(FOTOS / f"{it['id']}.jpg"), (x, y))
    if tipo == "h":
        _guia(d, m, m + sh, m + _AW, m + sh)
    else:
        for i in (1, 2):
            _guia(d, m + i * sw, m, m + i * sw, m + _AH)
    if tipo == "v":
        hoja = hoja.rotate(90, expand=True)   # siempre se manda en vertical a la impresora
    return hoja


# ----------------------------------------------------------------- IMPRESIÓN
# ----------------------------------------------------------------- ALERTAS Y ERRORES
if ES_WINDOWS:
    os.system("")                       # activa los colores en la consola de Windows
ROJO, VERDE, AMAR, FIN = "\033[1;91m", "\033[1;92m", "\033[1;93m", "\033[0m"
PROBLEMA = {"texto": None, "desde": 0.0, "ultimo_aviso": 0.0}      # problema ACTUAL de la impresora (None = todo bien)
_ultimo_push = {}
SIM_PROBLEMA = BASE / "sim_problema.txt"   # solo en modo simulado: crea este archivo con un texto (ej: sin papel) para PROBAR las alertas; bórralo para "arreglarlo"
SIM_ERROR = BASE / "sim_error.txt"         # solo en modo simulado: si existe, el envío a la impresora falla (prueba de errores)
CONSEJOS = (("papel", "Pon papel A4 foto en la bandeja y pulsa el boton de reanudar de la impresora. La cola sigue sola."),
            ("atasco", "Saca el papel atascado con cuidado y reanuda desde la impresora. La cola sigue sola."),
            ("tinta", "Revisa la tinta de la impresora (tanques). La cola sigue sola al resolverlo."),
            ("conexi", "Revisa que la impresora este encendida y conectada (USB o WiFi). La cola sigue sola."),
            ("puerta", "Cierra la tapa de la impresora. La cola sigue sola."))


def hora():
    return time.strftime("%H:%M:%S")


def pitido(n=3):
    try:
        if ES_WINDOWS:
            import winsound
            for _ in range(n):
                winsound.Beep(1200, 250)
                time.sleep(0.1)
        else:
            print("\a", end="", flush=True)
    except Exception:
        pass


def notificar(texto, prioridad="high"):
    """Aviso al celular por ntfy.sh (opcional: pon "ntfy": "un-nombre-secreto" en evento.json e instala la app ntfy)."""
    tema = str(CONFIG.get("ntfy") or "").strip()
    if not tema:
        return
    ahora = time.time()
    if ahora - _ultimo_push.get(texto, 0) < 600:        # no repite el mismo aviso en 10 min
        return
    _ultimo_push[texto] = ahora

    def _enviar():
        try:
            rq = urllib.request.Request("https://ntfy.sh/" + tema, data=texto.encode("utf-8"),
                                        headers={"Title": "Fotoro", "Priority": prioridad})
            urllib.request.urlopen(rq, timeout=8).read()
        except Exception as e:
            print(f"(no se pudo enviar el aviso al celular: {e})", flush=True)
    threading.Thread(target=_enviar, daemon=True).start()


def alerta(texto, consejo=""):
    print(f"\n{ROJO}{'!' * 66}\n  [{hora()}] PROBLEMA: {texto}{FIN}")
    if consejo:
        print(f"{AMAR}  >> {consejo}{FIN}")
    print(f"{ROJO}{'!' * 66}{FIN}\n", flush=True)
    pitido()
    notificar((texto + ". " + consejo).strip())


def consejo_de(texto):
    t = texto.lower()
    for clave, c in CONSEJOS:
        if clave in t:
            return c
    return "Revisa la impresora (luces, papel, tinta, cable o WiFi). La cola sigue sola al resolverlo."


def marcar_problema(texto):
    """La cola se queda esperando (no se pierde ningun pedido) mientras la impresora tenga un problema."""
    ahora = time.time()
    if PROBLEMA["texto"] != texto:
        PROBLEMA.update(texto=texto, desde=ahora, ultimo_aviso=ahora)
        alerta(texto, consejo_de(texto))
    elif ahora - PROBLEMA["ultimo_aviso"] > 120:
        PROBLEMA["ultimo_aviso"] = ahora
        print(f"{AMAR}[{hora()}] Sigue el problema ({texto}) desde hace {int((ahora - PROBLEMA['desde']) / 60)} min. Los pedidos esperan en la cola.{FIN}", flush=True)
        pitido(1)


def limpiar_problema():
    if PROBLEMA["texto"]:
        print(f"{VERDE}[{hora()}] OK: ya no hay problema ({PROBLEMA['texto']}). La cola continua.{FIN}", flush=True)
        notificar("Resuelto: la impresora volvio a la normalidad", "default")
        PROBLEMA.update(texto=None, desde=0.0)


def problema_actual():
    """Texto del problema de la impresora o None si esta lista (en modo simulado lee sim_problema.txt)."""
    try:
        if PUEDE_IMPRIMIR:
            return estado_impresora(elegir_impresora())
        return (SIM_PROBLEMA.read_text("utf-8").strip() or "problema simulado") if SIM_PROBLEMA.exists() else None
    except Exception as e:
        return f"no se pudo consultar la impresora: {e}"


def lista_impresoras():
    if not PUEDE_IMPRIMIR:
        return []
    fl = win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
    return [p[2] for p in win32print.EnumPrinters(fl)]


def elegir_impresora():
    """La elegida en el panel; si no, la primera Epson L395 (USB o WiFi); si no, la predeterminada."""
    nombres = lista_impresoras()
    if CONFIG["impresora"] in nombres:
        return CONFIG["impresora"]
    for clave in ("L395", "EPSON"):
        for n in nombres:
            if clave in n.upper() and "FAX" not in n.upper():
                return n
    return win32print.GetDefaultPrinter()


def estado_impresora(nombre):
    """Devuelve texto de problema o None si está lista."""
    try:
        h = win32print.OpenPrinter(nombre)
        info = win32print.GetPrinter(h, 2)
        win32print.ClosePrinter(h)
    except Exception as e:
        return f"no se pudo abrir: {e}"
    if info["Attributes"] & 0x400:     # PRINTER_ATTRIBUTE_WORK_OFFLINE
        return "sin conexión (revisa el WiFi de la impresora)"
    st = info["Status"]
    for bit, txt in ((0x80, "sin conexión"), (0x10, "sin papel"), (0x8, "atasco de papel"),
                     (0x2, "error"), (0x1, "en pausa"), (0x400000, "puerta abierta"), (0x40000, "sin tinta")):
        if st & bit:
            return txt
    return None


def _dc_a4(nombre, a5=False):
    """Contexto de impresión forzado a A4 vertical (da igual lo que tenga el driver por defecto)."""
    try:
        h = win32print.OpenPrinter(nombre)
        try:
            dm = win32print.GetPrinter(h, 2)["pDevMode"]
        finally:
            win32print.ClosePrinter(h)
        dm.PaperSize = 11 if a5 else 9        # DMPAPER_A5 / DMPAPER_A4
        dm.Orientation = 1                    # vertical
        dm.Fields |= win32con.DM_PAPERSIZE | win32con.DM_ORIENTATION
        if a5:                                # A5 explícito: 148 x 210 mm (en décimas de mm), para que el driver no deje el largo de A4
            dm.PaperWidth, dm.PaperLength = 1480, 2100
            dm.Fields |= win32con.DM_PAPERLENGTH | win32con.DM_PAPERWIDTH
        else:
            dm.Fields &= ~(win32con.DM_PAPERLENGTH | win32con.DM_PAPERWIDTH)
        return win32ui.CreateDCFromHandle(win32gui.CreateDC("WINSPOOL", nombre, dm))
    except Exception as e:
        print("No se pudo forzar A4 por código (se usa el papel del driver):", e)
        hdc = win32ui.CreateDC()
        hdc.CreatePrinterDC(nombre)
        return hdc


def _jobs(nombre):
    h = win32print.OpenPrinter(nombre)
    try:
        return {j["JobId"]: j for j in win32print.EnumJobs(h, 0, 100, 1)}
    finally:
        win32print.ClosePrinter(h)


def texto_job(st):
    for bit, txt in ((0x40, "sin papel"), (0x20, "impresora sin conexión"), (0x2, "error en la impresora"),
                     (0x400, "la impresora necesita atención (atasco, tinta o tapa)"), (0x200, "trabajo bloqueado en la impresora")):
        if st & bit:
            return txt
    return None


def enviar_a_windows(ruta, a5=False):
    """Manda la hoja al spooler de Windows. Devuelve (impresora, id del trabajo o None)."""
    if not PUEDE_IMPRIMIR:
        if SIM_ERROR.exists():
            raise RuntimeError("error simulado (sim_error.txt)")
        print(f"[SIMULADO] imprimiendo {ruta.name}")
        return "simulada", None
    nombre = elegir_impresora()
    try:
        previos = set(_jobs(nombre))
    except Exception:
        previos = set()
    print(f"[{hora()}] Imprimiendo {ruta.name} en '{nombre}'")
    hdc = _dc_a4(nombre, a5)
    pw, ph = hdc.GetDeviceCaps(110), hdc.GetDeviceCaps(111)   # tamaño físico
    ref = A5 if a5 else A4
    if abs(pw / ph - ref[0] / ref[1]) > 0.03:
        print(f"AVISO: el papel del driver no es {'A5' if a5 else 'A4'} ({pw}x{ph}); revisa Preferencias de impresión")
    ox, oy = hdc.GetDeviceCaps(112), hdc.GetDeviceCaps(113)   # margen no imprimible
    img = Image.open(ruta).convert("RGB")
    hdc.StartDoc(ruta.name)
    hdc.StartPage()
    print(f"   papel del driver: {pw}x{ph} px, margen no imprimible {ox},{oy}, imagen {img.size[0]}x{img.size[1]}")
    esc = min(pw / img.size[0], ph / img.size[1])            # nunca se estira: se mantiene la proporción de la hoja
    dw, dh = int(img.size[0] * esc), int(img.size[1] * esc)
    ImageWin.Dib(img).draw(hdc.GetHandleOutput(), (-ox, -oy, dw - ox, dh - oy))
    hdc.EndPage()
    hdc.EndDoc()
    hdc.DeleteDC()
    jid = None
    try:
        time.sleep(1)
        nuevos = [k for k in _jobs(nombre) if k not in previos]
        jid = nuevos[0] if nuevos else None
    except Exception:
        pass
    return nombre, jid


def esperar_impresion(nombre, jid):
    """Vigila la hoja hasta que sale. Si hay un problema (papel, tinta, atasco, sin conexión) la cola se queda
    esperando SIN perder pedidos, se avisa por la terminal, y sigue sola cuando se resuelve."""
    espera = 5 if not PUEDE_IMPRIMIR else CONFIG["seg_por_hoja"] * 0.8     # tiempo mínimo entre hojas (la impresora tarda)
    inicio = ultimo = time.time()
    buenos, borrado, demora_avisada = 0.0, False, False
    while True:
        time.sleep(2)
        ahora = time.time()
        dt, ultimo = ahora - ultimo, ahora
        problema, en_windows = None, False
        if ABORTAR.is_set():
            ABORTAR.clear()
            if PUEDE_IMPRIMIR and jid is not None:
                try:
                    h = win32print.OpenPrinter(nombre)
                    win32print.SetJob(h, jid, 0, None, win32print.JOB_CONTROL_DELETE)
                    win32print.ClosePrinter(h)
                except Exception as e:
                    print("No se pudo borrar el trabajo de la cola de Windows:", e)
            limpiar_problema()
            raise RuntimeError("hoja cancelada desde el panel")
        try:
            if PUEDE_IMPRIMIR:
                if jid is not None:
                    j = _jobs(nombre).get(jid)
                    if j:
                        en_windows = True
                        if j["Status"] & 0x104:       # borrándose / borrado
                            borrado = True
                        problema = texto_job(j["Status"])
                problema = problema or estado_impresora(nombre)
            else:
                problema = problema_actual()
        except Exception as e:
            print("(no se pudo leer el estado de la impresora:", e, ")")
        if borrado and not en_windows:
            raise RuntimeError("la hoja se canceló en la cola de Windows")
        if problema:
            marcar_problema(problema)
        else:
            limpiar_problema()
            buenos += dt
            if ahora - inicio > max(CONFIG["seg_por_hoja"] * 3, 240) and not demora_avisada and PUEDE_IMPRIMIR:
                demora_avisada = True
                alerta("La hoja lleva demasiado tiempo imprimiéndose", "Mira la impresora: puede faltar papel, haber un atasco o estar apagada.")
        if not en_windows and buenos >= espera:
            return
        if ahora - inicio > 7200:
            raise RuntimeError("la impresora no respondió en 2 horas")


forzar = threading.Event()
ULTIMO_ERROR = [None]


FALLOS = [0]                  # hojas con error seguidas
ABORTAR = threading.Event()  # el panel pide cancelar la hoja que se está imprimiendo


def trabajador():
    """Vigila que el hilo de impresión nunca muera: si pasa algo inesperado, avisa y se reinicia solo."""
    while True:
        try:
            _trabajar()
        except Exception:
            print(f"{ROJO}[{hora()}] Error interno en la cola de impresión:\n{traceback.format_exc()}{FIN}", flush=True)
            with lock:
                for i in cola:
                    if i["estado"] == "imprimiendo":
                        i["estado"] = "error"
                guardar_cola()
            alerta("La cola de impresión se reinició por un error interno", "Revisa los pedidos en el panel; los marcados con error se pueden reimprimir.")
            time.sleep(3)


def _trabajar():
    """Cada pedido = una hoja propia. Se imprime en cuanto llega, sin esperar a nadie."""
    ultimo_chequeo, p_actual = 0.0, None
    while True:
        time.sleep(1)
        with lock:
            hay_real = any(i["estado"] == "en_cola" and not i.get("demo") for i in cola) and not CONFIG["pausado"]
        if time.time() - ultimo_chequeo > 3:      # ¿la impresora está bien? (papel, conexión, tinta...)
            ultimo_chequeo = time.time()
            p_actual = problema_actual()
            if p_actual and (hay_real or PROBLEMA["texto"]):
                marcar_problema(p_actual)
            elif not p_actual:
                limpiar_problema()
        with lock:
            pend = [i for i in cola if i["estado"] == "en_cola"]
            if CONFIG["pausado"]:
                pend = [i for i in pend if i.get("demo")]
            if not pend:
                continue
            orden = []
            for i in sorted(pend, key=lambda i: not i.get("demo")):   # los demo no hacen fila
                if i["pedido"] not in orden:
                    orden.append(i["pedido"])
            grupos = {pid: [i for i in pend if i["pedido"] == pid][:CAP[next(j for j in pend if j["pedido"] == pid)["tipo"]]] for pid in orden}
            es_a5 = lambda g: CONFIG.get("a5_modo") == "pareja" and TIPO_TAM.get(g[0]["tipo"]) == "A5" and not g[0].get("demo")
            grupo = grupo2 = None
            for pid in orden:
                g = grupos[pid]
                if not es_a5(g):
                    grupo = g
                    break
                pareja = next((p2 for p2 in orden if p2 != pid and es_a5(grupos[p2])), None)   # 2 pedidos A5 comparten una hoja A4
                if pareja:
                    grupo, grupo2 = g, grupos[pareja]
                    break
                if forzar.is_set() or time.time() - g[0]["t"] >= float(CONFIG.get("espera_pareja_seg") or 0):
                    grupo = g                      # nadie más vino: sale sola (la otra mitad queda en blanco)
                    break
            if grupo is None:
                continue                           # un A5 esperando pareja unos segundos
            primero = grupo[0]
            if p_actual and not primero.get("demo"):
                continue                        # la impresora tiene un problema: el pedido espera en la cola, no se pierde
            tipo = grupo[0]["tipo"]
            hoja_id = time.strftime("%H%M%S") + "_" + uuid.uuid4().hex[:4]
            for i in grupo + (grupo2 or []):
                i["estado"], i["hoja"] = "imprimiendo", hoja_id
            guardar_cola()
        nuevo = "error"
        en_envio = False
        try:
            ruta = PAGINAS / f"hoja_{hoja_id}.jpg"
            a5_directo = TIPO_TAM.get(tipo) == "A5" and CONFIG.get("a5_modo") != "pareja"
            if a5_directo:
                im_a5 = armar_hoja(grupo, tipo)
                im_a5.save(PAGINAS / f"hoja_{hoja_id}_{grupo[0]['pedido']}.jpg", quality=92, dpi=(300, 300))
                im_a5.save(ruta, quality=95, dpi=(300, 300))
            elif TIPO_TAM.get(tipo) == "A5":
                pags = [(grupo, armar_hoja(grupo, tipo))] + ([(grupo2, armar_hoja(grupo2, grupo2[0]["tipo"]))] if grupo2 else [])
                for g_, im_ in pags:          # cada pedido conserva su página A5 (para mostrársela a su dueño)
                    im_.save(PAGINAS / f"hoja_{hoja_id}_{g_[0]['pedido']}.jpg", quality=92, dpi=(300, 300))
                doble = Image.new("RGB", (A4[1], A4[0]), "white")                  # A4 horizontal con 2 A5; se gira para mandarlo vertical
                for k_, (g_, im_) in enumerate(pags):
                    doble.paste(im_, (k_ * A5[0], 0))
                ImageDraw.Draw(doble).line([A5[0], 0, A5[0], A4[0]], fill=(150, 150, 150), width=1)
                doble.rotate(90, expand=True).save(ruta, quality=95, dpi=(300, 300))
            else:
                armar_hoja(grupo, tipo).save(ruta, quality=95, dpi=(300, 300))
            if grupo[0].get("demo"):
                time.sleep(2)            # simulación: nunca llega a la impresora
                nuevo = "demo"
            else:
                en_envio = True
                for intento in (1, 2, 3):          # si falla el ENVÍO a la impresora, reintenta (no duplica: aún no salió)
                    try:
                        nombre_imp, jid = enviar_a_windows(ruta, a5_directo)
                        break
                    except Exception as e:
                        if intento == 3:
                            raise
                        print(f"{AMAR}[{hora()}] No se pudo enviar la hoja a la impresora ({e}). Reintento {intento}/2 en 8 s...{FIN}", flush=True)
                        time.sleep(8)
                en_envio = False
                ABORTAR.clear()
                esperar_impresion(nombre_imp, jid)
                nuevo = "impreso"
            FALLOS[0] = 0
        except Exception as e:
            print(f"{ROJO}[{hora()}] ERROR con la hoja de {grupo[0]['nombre']}: {e}{FIN}\n{traceback.format_exc()}", flush=True)
            ULTIMO_ERROR[0] = f"{grupo[0]['nombre']}: {e}"
            nuevo = "error"
            FALLOS[0] += 1 if en_envio else 0      # solo cuenta si falló el envío a la impresora (no una foto dañada)
            alerta(f"Falló la hoja de {grupo[0]['nombre']}: {e}", "Quedó como 'error' en el panel; puedes reimprimirla.")
            if en_envio and FALLOS[0] >= CONFIG["errores_para_pausar"]:
                CONFIG["pausado"] = True
                alerta("Cola PAUSADA sola: no se pudo enviar a la impresora (los demás pedidos esperan, no se pierden)", "Revisa la impresora y pulsa 'Reanudar' en el panel para seguir.")
        with lock:
            for i in grupo + (grupo2 or []):
                i["estado"] = nuevo
            guardar_cola()


def estimar(pedido_id):
    """Hojas (pedidos) que faltan hasta que salga este pedido -> segundos."""
    with lock:
        mios = [i for i in cola if i["pedido"] == pedido_id]
        if not mios:
            return None
        if not any(i["estado"] in ("en_cola", "imprimiendo") for i in mios):
            return {"items": mios, "hojas_antes": 0, "seg": 0}
        if mios[0].get("demo"):
            return {"items": mios, "hojas_antes": 0, "seg": 5}
        if any(i["estado"] == "imprimiendo" for i in mios):
            return {"items": mios, "hojas_antes": 0, "seg": CONFIG["seg_por_hoja"]}
        orden = []
        for i in cola:
            if i["estado"] == "en_cola" and not i.get("demo") and i["pedido"] not in orden:
                orden.append(i["pedido"])
        hojas = (orden.index(pedido_id) + 1) if pedido_id in orden else 1
        if any(i["estado"] == "imprimiendo" for i in cola):
            hojas += 1
        return {"items": mios, "hojas_antes": hojas - 1, "seg": hojas * CONFIG["seg_por_hoja"]}


# ----------------------------------------------------------------- TÚNEL (datos móviles)
# cloudflared.exe publica SOLO el puerto 8000 (esta app). Nada más de la laptop queda expuesto.
TUNEL = {"url": None, "estado": "sin cloudflared.exe (solo WiFi)"}


def iniciar_tunel():
    exe = BASE / ("cloudflared.exe" if ES_WINDOWS else "cloudflared")
    exe = str(exe) if exe.exists() else shutil.which("cloudflared")
    if not exe:
        return
    TUNEL["estado"] = "conectando..."

    def correr():
        while True:
            try:
                p = subprocess.Popen([exe, "tunnel", "--no-autoupdate", "--url", f"http://localhost:{PUERTO}"],
                                     stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True,
                                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                for linea in p.stderr:
                    m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", linea)
                    if m and TUNEL["url"] != m.group(0):
                        TUNEL["url"], TUNEL["estado"] = m.group(0), "activo"
                        print(f"\n  >>> INVITADOS POR INTERNET: {m.group(0)}")
                        if CONFIG["admin_remoto"]:
                            print(f"  >>> PANEL ADMIN DESDE OTRA RED: {m.group(0)}/admin   (clave remota: {CONFIG['clave_remota']})\n")
                        notificar(f"Enlace de invitados: {m.group(0)}/  |  Panel: {m.group(0)}/admin", "default")
                p.wait()
            except Exception as e:
                print("Túnel falló:", e)
            TUNEL["url"], TUNEL["estado"] = None, "reconectando..."
            time.sleep(5)

    threading.Thread(target=correr, daemon=True).start()


def url_invitados():
    return (TUNEL["url"] + "/") if TUNEL["url"] else f"http://{ip_local()}:{PUERTO}/"


# ----------------------------------------------------------------- SEGURIDAD
MAX_MB = 15                       # tamaño máximo por foto
LIMITE_ENVIOS = (6, 600)          # máx 6 envíos cada 10 min por persona
Image.MAX_IMAGE_PIXELS = 60_000_000
envios_por_ip = defaultdict(list)
RUTAS_PUBLICAS = ("/", "/api/config", "/api/pedido")   # lo único accesible desde internet


def desde_internet(req):
    """True si viene por el túnel o de fuera de la red local. El panel se abre desde la laptop
    o desde un celular conectado al MISMO WiFi (con PIN); nunca desde internet."""
    if req.headers.get("cf-connecting-ip"):
        return True
    import ipaddress
    try:
        ip = ipaddress.ip_address(req.client.host)
        return not (ip.is_loopback or ip.is_private)
    except ValueError:
        return True


def ip_cliente(req):
    return req.headers.get("cf-connecting-ip") or req.client.host


# ----------------------------------------------------------------- WEB
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


CTX = contextvars.ContextVar("ctx", default={"remoto": False, "ip": "?"})
FALLOS_PIN = defaultdict(list)      # intentos fallidos de clave remota por IP
BLOQUEO = {}                        # IP -> hasta cuándo está bloqueada


@app.middleware("http")
async def filtro(req: Request, call_next):
    ruta = req.url.path
    remoto, ip = desde_internet(req), ip_cliente(req)
    CTX.set({"remoto": remoto, "ip": ip})
    publica = ruta in ("/", "/api/config") or ruta == "/api/previa" or ruta.startswith("/api/pedido") or ruta.startswith("/marcos/")
    if remoto and not publica:
        es_admin = ruta == "/admin" or ruta.startswith(("/api/admin/", "/foto/", "/hoja_admin/"))
        if not (es_admin and CONFIG["admin_remoto"]):
            return JSONResponse({"detail": "No disponible"}, status_code=403)
        if time.time() < BLOQUEO.get(ip, 0):
            return JSONResponse({"detail": "Demasiados intentos fallidos. Espera 30 minutos."}, status_code=429)
    r = await call_next(req)
    r.headers["X-Content-Type-Options"] = "nosniff"
    return r


def ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


def check_pin(pin):
    """En la laptop o el mismo WiFi: el PIN. Desde internet (otra red): la clave remota, con bloqueo si se equivocan."""
    ctx = CTX.get()
    if ctx["remoto"]:
        ok = bool(CONFIG["clave_remota"]) and secrets.compare_digest(str(pin).encode(), CONFIG["clave_remota"].encode())
        if not ok:
            ip, ahora = ctx["ip"], time.time()
            f = [t for t in FALLOS_PIN[ip] if ahora - t < 900] + [ahora]
            FALLOS_PIN[ip] = f
            if len(f) >= 5:
                BLOQUEO[ip], FALLOS_PIN[ip] = ahora + 1800, []
                alerta(f"Varios intentos fallidos de entrar al panel desde internet (IP {ip}). Bloqueada 30 min.")
            raise HTTPException(403, "Clave incorrecta")
        return
    if not secrets.compare_digest(str(pin).encode(), str(CONFIG["pin_admin"]).encode()):
        raise HTTPException(403, "PIN incorrecto")


@app.get("/", response_class=HTMLResponse)
def inicio():
    return (BASE / "static" / "index.html").read_text("utf-8")


@app.get("/admin", response_class=HTMLResponse)
def admin():
    return (BASE / "static" / "admin.html").read_text("utf-8")


@app.get("/qr", response_class=HTMLResponse)
def qr_page():
    from urllib.parse import quote
    url = url_invitados()
    html = (Path(__file__).parent / "static" / "qr.html").read_text(encoding="utf-8")
    return (html.replace("@@URLQ@@", quote(url, safe="")).replace("@@URL@@", url)
                .replace("@@EVENTO@@", CONFIG.get("evento", "")))


@app.get("/qr.json")
def qr_json():
    return {"url": url_invitados()}


@app.get("/qr.png")
def qr_png():
    import qrcode
    buf = io.BytesIO()
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=14, border=2)
    qr.add_data(url_invitados())
    qr.make(fit=True)
    qr.make_image(fill_color="black", back_color="white").save(buf, "PNG")
    return Response(buf.getvalue(), media_type="image/png")


def ventana(mid, tipo):
    """Rectángulo transparente del marco (donde se ve la foto), en coordenadas del espacio."""
    k = (mid, tipo)
    if k not in VENTANAS:
        im = imagen_marco(mid, tipo)
        bb = im.getchannel("A").point(lambda v: 255 if v < 128 else 0).getbbox()
        VENTANAS[k] = list(bb) if bb else [0, 0, *SLOT[tipo]]
    return VENTANAS[k]


@app.get("/api/config")
def api_config():
    return {"formatos": [t for t in TIPOS_TODOS if t != "t" and CONFIG["formatos"].get(t, True) and CONFIG["tamanos"].get(TIPO_TAM[t], True)],
            "tamanos": [k for k in ("A4", "A5") if CONFIG["tamanos"].get(k, True)], "tam_de": TIPO_TAM,
            "marcos": marcos_activos(), "slot": SLOT, "cap": CAP, "demo": CONFIG["demo"], "evento": CONFIG["evento"],
            "tira": TIRA, "area": [_AW, _AH], "areas": {k: list(v) for k, v in AREAS.items()}, "combos": {k: [[c[0], c[3] - c[1], c[4] - c[2], c[1], c[2]] for c in v] for k, v in COMBOS.items()},
            "ventanas": {m["id"]: {t: ventana(m["id"], t) for t in ("h", "v") if t in m["tipos"]} for m in marcos_activos()},
            "tiras": {m["id"]: ventanas_tira(m["id"]) for m in marcos_activos() if "t" in m["tipos"]}}


@app.get("/marcos/{mid}_{tipo}.png")
def marco_png(mid: str, tipo: str, mini: int = 0):
    m = next((x for x in MARCOS_DEF if x["id"] == mid), None)
    if tipo not in SLOT or not m or tipo not in m["tipos"]:
        raise HTTPException(404)
    if mini:   # versiones livianas para el celular (1 = 420 px, 2 = 900 px): cargan rápido por datos móviles
        return Response(miniatura(mid, tipo, 420 if mini == 1 else 900), media_type="image/png", headers={"Cache-Control": "public, max-age=600"})
    return Response(png_marco(mid, tipo), media_type="image/png", headers={"Cache-Control": "no-cache"})


@app.post("/api/pedido")
async def nuevo_pedido(req: Request, nombre: str = Form(...), tipo: str = Form(...), marco: str = Form(...),
                       fotos: list[UploadFile] = File(...), marcos: str = Form("")):
    ip = ip_cliente(req)
    ahora = time.time()
    envios_por_ip[ip] = [t for t in envios_por_ip[ip] if ahora - t < LIMITE_ENVIOS[1]]
    if len(envios_por_ip[ip]) >= LIMITE_ENVIOS[0]:
        raise HTTPException(429, "Ya enviaste varias fotos, espera unos minutos")
    envios_por_ip[ip].append(ahora)
    nombre = nombre.strip()[:40] or "Invitado"
    if tipo not in SLOT:
        raise HTTPException(400, "Orientación no válida")
    if not CONFIG["formatos"].get(tipo, True) or not CONFIG["tamanos"].get(TIPO_TAM.get(tipo, "A4"), True):
        raise HTTPException(400, "Ese formato no está disponible ahora. Elige otro.")
    validos = {x["id"] for x in marcos_activos() if all(q in x["tipos"] for q in TIPOS_MARCO.get(tipo, (tipo,)))}
    mid_def = marco if marco in validos else "ninguno"
    try:
        lista = json.loads(marcos) if marcos else []
    except Exception:
        lista = []
    if not isinstance(lista, list):
        lista = []
    if not 1 <= len(fotos) <= CAP[tipo]:
        raise HTTPException(400, f"Máximo {CAP[tipo]} fotos en esta hoja")
    pedido = uuid.uuid4().hex[:16]
    nuevos = []
    if tipo in ("g", "e"):   # marcos distintos: g = uno por foto, e = uno por tira de 3. Respeta los del invitado si son válidos y no se repiten; si no, al azar sin repetir
        lista_g = _marcos_azar(tipo, lista, len(fotos), validos)
    for n, up in enumerate(fotos):
        mid = lista_g[n] if tipo in ("g", "e") else mid_def if tipo in RAW else (lista[n] if n < len(lista) and lista[n] in validos else mid_def)
        try:
            datos = await up.read(MAX_MB * 1024 * 1024 + 1)
            if len(datos) > MAX_MB * 1024 * 1024:
                raise ValueError("muy grande")
            img = Image.open(io.BytesIO(datos))
            img = ImageOps.exif_transpose(img).convert("RGB")
        except Exception:
            raise HTTPException(400, "Archivo de imagen no válido")
        fid = f"{time.strftime('%H%M%S')}_{pedido}_{len(nuevos)}"
        img.save(ORIG / f"{fid}.jpg", quality=92)
        if tipo in RAW:     # en la tira el marco se aplica a la tira completa al armar la hoja
            img.save(FOTOS / f"{fid}.jpg", quality=93)
        else:
            aplicar_marco(img, mid, tipo).save(FOTOS / f"{fid}.jpg", quality=93, dpi=(300, 300))
        nuevos.append({"id": fid, "pedido": pedido, "nombre": nombre, "tipo": tipo,
                       "marco": mid, "estado": "en_cola", "t": time.time(), "hoja": None,
                       "demo": CONFIG["demo"]})
    with lock:
        cola.extend(nuevos)
        guardar_cola()
    return {"pedido": pedido}


@app.post("/api/previa")
async def previa_combo(tipo: str = Form(...), marco: str = Form(...), nombre: str = Form("Invitado"), fotos: list[UploadFile] = File(...), marcos: str = Form("")):
    if tipo not in COMBOS or not 1 <= len(fotos) <= CAP[tipo]:
        raise HTTPException(400, "Formato no válido")
    validos = {x["id"] for x in marcos_activos() if all(q in x["tipos"] for q in TIPOS_MARCO[tipo])}
    mid = marco if marco in validos else "ninguno"
    try:
        lista_p = json.loads(marcos) if marcos else []
    except Exception:
        lista_p = []
    items = []
    for n, up in enumerate(fotos):
        try:
            img = ImageOps.exif_transpose(Image.open(io.BytesIO(await up.read(MAX_MB * 1024 * 1024)))).convert("RGB")
        except Exception:
            raise HTTPException(400, "Archivo de imagen no válido")
        items.append({"img": img, "marco": mid, "nombre": nombre})
    if tipo in ("g", "e"):
        for it, mp in zip(items, _marcos_azar(tipo, lista_p, len(items), validos)):
            it["marco"] = mp
    while len(items) < 3 and tipo in ("d", "f", "a5d", "a5f"):      # la tira siempre pide 3 huecos
        items.append({"img": Image.new("RGB", (10, 10), "white"), "marco": mid, "nombre": nombre})
    hoja = armar_hoja(items, tipo)
    if tipo == "e":
        hoja = hoja.rotate(-90, expand=True)         # la vista previa se muestra horizontal
    hoja.thumbnail((900, 1300))
    buf = io.BytesIO(); hoja.save(buf, "JPEG", quality=85)
    return Response(buf.getvalue(), media_type="image/jpeg")


@app.get("/api/pedido/{pid}")
def ver_pedido(pid: str):
    r = estimar(pid)
    if r is None:
        raise HTTPException(404)
    it = r["items"]
    return {"estados": [i["estado"] for i in it], "hojas_antes": r["hojas_antes"],
            "seg": r["seg"], "pausado": CONFIG["pausado"], "tipo": it[0]["tipo"], "t": it[0]["t"],
            "nombre": it[0]["nombre"], "fotos": len(it), "demo": bool(it[0].get("demo")), "problema": bool(PROBLEMA["texto"]),
            "hoja": bool(it[0].get("hoja")) and all(i["estado"] in ("impreso", "demo") for i in it)}


@app.get("/api/pedido/{pid}/hoja.jpg")
def hoja_pedido(pid: str):
    """Vista de la hoja tal como quedó (o quedaría) impresa."""
    with lock:
        it = [i for i in cola if i["pedido"] == pid]
    if not it or not it[0].get("hoja"):
        raise HTTPException(404)
    p = PAGINAS / f"hoja_{Path(it[0]['hoja']).name}.jpg"
    if TIPO_TAM.get(it[0]["tipo"]) == "A5" and (PAGINAS / f"hoja_{Path(it[0]['hoja']).name}_{pid}.jpg").exists():
        p = PAGINAS / f"hoja_{Path(it[0]['hoja']).name}_{pid}.jpg"     # solo su página A5, no la del compañero de hoja
    vp = PAGINAS / "vista" / p.name
    if not p.exists():
        raise HTTPException(404)
    if not vp.exists():
        vp.parent.mkdir(exist_ok=True)
        im = Image.open(p)
        if it[0]["tipo"] in ("v", "e"):
            im = im.rotate(-90, expand=True)   # se imprime girada; se muestra como se ve
        im.thumbnail((1100, 1100)); im.save(vp, quality=82)
    return FileResponse(vp, headers={"Cache-Control": "max-age=86400"})


@app.get("/hoja_admin/{pid}.jpg")
def hoja_admin(pid: str, pin: str = ""):
    """Miniatura de la hoja A4 tal como se manda a imprimir (para el panel)."""
    check_pin(pin)
    with lock:
        it = [dict(i) for i in cola if i["pedido"] == pid]
    if not it:
        raise HTTPException(404)
    vp = PAGINAS / "vista" / f"adm_{pid}_{len(it)}.jpg"
    if not vp.exists():
        vp.parent.mkdir(exist_ok=True)
        try:
            im = armar_hoja(it, it[0]["tipo"])
        except Exception as e:
            print(f"(no se pudo armar la vista del pedido {pid}: {e})")
            ph = Image.new("RGB", (420, 300), (235, 235, 238))
            ImageDraw.Draw(ph).text((24, 130), "Vista no disponible (falta la foto)", font=fuente(22), fill=(110, 110, 120))
            buf = io.BytesIO(); ph.save(buf, "JPEG", quality=80)
            return Response(buf.getvalue(), media_type="image/jpeg", headers={"Cache-Control": "no-store"})
        if it[0]["tipo"] in ("v", "e"):
            im = im.rotate(-90, expand=True)   # se imprime girada; se muestra como se ve
        im.thumbnail((700, 700))
        im.save(vp, quality=80)
    return FileResponse(vp, headers={"Cache-Control": "max-age=3600"})


@app.get("/api/pedido/{pid}/mini/{n}.jpg")
def mini_pedido(pid: str, n: int):
    """Miniatura de una foto del pedido (el id del pedido funciona como llave)."""
    with lock:
        it = [i for i in cola if i["pedido"] == pid]
    if not 0 <= n < len(it):
        raise HTTPException(404)
    p = FOTOS / f"{it[n]['id']}.jpg"
    mp = FOTOS / "mini" / p.name
    if not mp.exists():
        mp.parent.mkdir(exist_ok=True)
        im = Image.open(p); im.thumbnail((360, 360)); im.save(mp, quality=80)
    return FileResponse(mp, headers={"Cache-Control": "max-age=86400"})


# ---- admin
@app.get("/api/admin/cola")
def admin_cola(pin: str):
    check_pin(pin)
    with lock:
        return {"cola": cola[-300:][::-1], "config": CONFIG, "simulado": not PUEDE_IMPRIMIR,
                "url": url_invitados(), "tunel": TUNEL["estado"], "panel_celular": f"http://{ip_local()}:{PUERTO}/admin",
                "categorias": [{"id": k, "nombre": c["nombre"], "icono": c["icono"], "evento": c["evento"],
                               "marcos": sum(1 for m in MARCOS_DEF if m["cat"] == k)} for k, c in CATEGORIAS.items()],
                "marcos": [{**m, "ocultos": [t for t in m["tipos"] if not marco_visible(m["id"], t)]} for m in MARCOS_DEF], "impresoras": lista_impresoras(), "impresora_usada": elegir_impresora() if PUEDE_IMPRIMIR else None,
                "ultimo_error": ULTIMO_ERROR[0], "problema": (estado_impresora(elegir_impresora()) if PUEDE_IMPRIMIR else None),
                "alerta": {"texto": PROBLEMA["texto"], "desde": PROBLEMA["desde"], "consejo": consejo_de(PROBLEMA["texto"]) if PROBLEMA["texto"] else None},
                "imprimiendo": any(i["estado"] == "imprimiendo" and not i.get("demo") for i in cola),
                "remoto": {"activo": bool(CONFIG["admin_remoto"]), "url": (TUNEL["url"] + "/admin") if TUNEL["url"] else None, "clave": CONFIG["clave_remota"], "ntfy": bool(CONFIG["ntfy"])},
                "esta_remoto": CTX.get()["remoto"]}


@app.post("/api/admin/{accion}")
def admin_accion(accion: str, pin: str, id: str = "", valor: str = ""):
    global MARCOS_DEF
    check_pin(pin)
    with lock:
        it = next((i for i in cola if i["id"] == id), None)
        if accion == "pausar":
            CONFIG["pausado"] = True
        elif accion == "reanudar":
            CONFIG["pausado"] = False
        elif accion == "copias_tira" and valor in ("1", "2", "3"):
            CONFIG["copias_tira"] = int(valor)
        elif accion == "categoria" and id in CATEGORIAS:
            antes = CONFIG["categoria_activa"]
            CONFIG["categoria_activa"] = id
            if formatos_sin_marco(CONFIG["formatos"], CONFIG["marcos_off"]):
                CONFIG["categoria_activa"] = antes
                raise HTTPException(400, "Esa categoría no tiene marcos visibles para algún formato activo")
            aplicar_categoria()
            guardar_ajustes()
        elif accion == "marco" and valor in ("0", "1"):
            mid, _, t = id.rpartition("_")
            if t in ("h", "v", "t") and any(m["id"] == mid and t in m["tipos"] for m in MARCOS_DEF):
                clave = id
            elif any(m["id"] == id for m in MARCOS_DEF):
                clave = id
            else:
                raise HTTPException(400, "Marco no válido")
            off = [x for x in CONFIG["marcos_off"] if x != clave] + ([clave] if valor == "0" else [])
            malos = formatos_sin_marco(CONFIG["formatos"], off)
            if malos:
                raise HTTPException(400, "Cada formato activo necesita al menos un marco visible (revisa: " + ", ".join(malos) + ")")
            CONFIG["marcos_off"] = off
            guardar_ajustes()
        elif accion == "tamano" and id in ("A4", "A5") and valor in ("0", "1"):
            nuevo = {**CONFIG["tamanos"], id: valor == "1"}
            if not any(nuevo.values()):
                raise HTTPException(400, "Deja al menos un tamaño activo")
            CONFIG["tamanos"] = nuevo
            guardar_ajustes()
        elif accion == "formato" and id in TIPOS_TODOS and valor in ("0", "1"):
            nuevo = {**CONFIG["formatos"], id: valor == "1"}
            if not any(nuevo.values()):
                raise HTTPException(400, "Deja al menos un formato activo")
            if formatos_sin_marco(nuevo, CONFIG["marcos_off"]):
                raise HTTPException(400, "Ese formato no tiene marcos visibles; muestra uno primero")
            CONFIG["formatos"] = nuevo
            guardar_ajustes()
        elif accion == "recargar_marcos":
            VENTANAS.clear()
            MARCOS_DEF = cargar_marcos()
        elif accion == "demo_on":
            CONFIG["demo"] = True
        elif accion == "demo_off":
            CONFIG["demo"] = False
        elif accion == "imprimir_ya":
            forzar.set()
        elif accion == "cancelar_pedido":
            for i in cola:
                if i["pedido"] == id and i["estado"] == "en_cola":
                    i["estado"] = "cancelado"
        elif accion == "reimprimir_pedido":
            orig = [i for i in cola if i["pedido"] == id and i["estado"] != "cancelado"] or \
                   [i for i in cola if i["pedido"] == id]
            nuevo_pid = uuid.uuid4().hex[:16]
            for i in orig:
                nid = f"{i['id'].split('_r')[0]}_r{uuid.uuid4().hex[:3]}"
                (FOTOS / f"{nid}.jpg").write_bytes((FOTOS / f"{i['id']}.jpg").read_bytes())
                if (ORIG / f"{i['id']}.jpg").exists():
                    (ORIG / f"{nid}.jpg").write_bytes((ORIG / f"{i['id']}.jpg").read_bytes())
                cola.append({**i, "id": nid, "pedido": nuevo_pid, "reimpresion_de": id, "demo": CONFIG["demo"],
                             "estado": "en_cola", "t": time.time(), "hoja": None})
        elif accion == "cancelar" and it and it["estado"] == "en_cola":
            it["estado"] = "cancelado"
        elif accion == "reimprimir" and it:
            nid = f"{it['id']}_r{uuid.uuid4().hex[:3]}"
            (FOTOS / f"{nid}.jpg").write_bytes((FOTOS / f"{it['id']}.jpg").read_bytes())
            if (ORIG / f"{it['id']}.jpg").exists():
                (ORIG / f"{nid}.jpg").write_bytes((ORIG / f"{it['id']}.jpg").read_bytes())
            cola.append({**it, "id": nid, "pedido": "r" + uuid.uuid4().hex[:7], "estado": "en_cola",
                         "t": time.time(), "hoja": None})
        elif accion == "clave_remota":
            v = valor.strip()
            if not 6 <= len(v) <= 64:
                raise HTTPException(400, "La clave debe tener entre 6 y 64 caracteres")
            CONFIG["clave_remota"] = v
            guardar_ajustes()
        elif accion == "abortar_hoja":
            ABORTAR.set()
        elif accion == "reintentar":
            FALLOS[0] = 0
            CONFIG["pausado"] = False
        elif accion == "impresora":
            CONFIG["impresora"] = valor or None
        elif accion == "prueba":
            fid = "prueba_" + uuid.uuid4().hex[:4]
            img = Image.new("RGB", SLOT["h"], (230, 200, 120))
            ImageDraw.Draw(img).text((200, 600), "HOJA DE PRUEBA", font=fuente(160), fill=(80, 50, 20))
            aplicar_marco(img, "ninguno", "h").save(FOTOS / f"{fid}.jpg", quality=90)
            cola.append({"id": fid, "pedido": "prueba_" + uuid.uuid4().hex[:6], "nombre": "PRUEBA", "tipo": "h", "marco": "ninguno",
                         "estado": "en_cola", "t": time.time(), "hoja": None})
            forzar.set()
        elif accion == "seg_por_hoja" and valor.isdigit():
            CONFIG["seg_por_hoja"] = int(valor)
        elif accion == "espera_completar" and valor.isdigit():
            CONFIG["espera_completar"] = int(valor)
        else:
            raise HTTPException(400, "Acción no válida")
        guardar_cola()
    return {"ok": True}


@app.get("/foto/{fid}.jpg")
def ver_foto(fid: str, pin: str):
    check_pin(pin)
    p = FOTOS / f"{Path(fid).name}.jpg"
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(p)


def mantener_despierto():
    """Windows: evita que la laptop se SUSPENDA mientras el programa corre (la pantalla sí puede apagarse)."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
        def _bucle():
            while True:
                ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
                time.sleep(30)          # se renueva cada 30 s; si el programa se cierra, Windows vuelve a poder dormir
        threading.Thread(target=_bucle, daemon=True).start()
        print("  ✔ Laptop en modo 'no suspender' mientras este programa esté abierto (la pantalla puede apagarse).")
    except Exception as e:
        print(f"  ⚠ No pude activar 'no suspender': {e}")


if __name__ == "__main__":
    import uvicorn
    mantener_despierto()
    cargar_cola()
    threading.Thread(target=trabajador, daemon=True).start()
    iniciar_tunel()
    ip = ip_local()
    print("=" * 60)
    print(f"  Invitados:  http://{ip}:{PUERTO}/")
    print(f"  QR (proyéctalo o imprímelo):  http://localhost:{PUERTO}/qr")
    print(f"  Panel admin: http://localhost:{PUERTO}/admin?pin={CONFIG['pin_admin']}")
    print(f"  Panel en tu CELULAR (mismo WiFi): http://{ip}:{PUERTO}/admin  (te pide el PIN)")
    print(f"  Panel desde OTRA RED: {'sí, con el enlace del QR + /admin y la clave remota: ' + CONFIG['clave_remota'] if CONFIG['admin_remoto'] else 'desactivado'}")
    print(f"  Avisos al celular (ntfy): {CONFIG['ntfy'] or 'no configurado (opcional, mira LEEME.txt)'}")
    print(f"  Impresión real: {'SÍ' if PUEDE_IMPRIMIR else 'NO (modo simulado)'}")
    if PUEDE_IMPRIMIR:
        print(f"  Impresoras: {lista_impresoras()}")
        print(f"  Usando: {elegir_impresora()}  |  estado: {estado_impresora(elegir_impresora()) or 'lista'}")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=PUERTO, log_level="warning")
