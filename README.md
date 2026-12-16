<div align="center">

<img src="brand/fotoro/FOTORO-logo-horizontal.png" alt="Fotoro" height="110">

### Imprime las fotos del evento al instante

Los invitados escanean un QR, eligen sus fotos y el marco, y la impresora del anfitrión hace el resto.

![rama](https://img.shields.io/badge/rama-fotoro--eventos-FF7A1A)
![python](https://img.shields.io/badge/python-3.10%2B-0F1D3A)
![licencia](https://img.shields.io/badge/licencia-MIT-0E9F5E)

</div>

> Esta rama es la **variante para eventos** de [Printo](../../tree/main). Comparte el mismo motor de impresión.

## Cómo funciona

1. 🪧 El anfitrión imprime el **cartel QR** y lo pega en la mesa.
2. 📱 El invitado escanea, escribe su nombre y elige **tamaño de hoja** (A4 o A5) y **formato**.
3. 🖼️ Sube fotos, las acomoda y elige un **marco** para cada una.
4. 🖨️ El pedido entra a la **cola** y se imprime solo.

## Identidad
<img src="mockups/fotoro/01-identidad-fotoro.png" alt="Identidad Fotoro">

## La página de los invitados
<img src="mockups/fotoro/02-pagina-invitados.png" alt="Página de invitados">

## Hojas listas para cortar
<img src="mockups/fotoro/03-hojas-impresas.png" alt="Hojas impresas">

<sub>Fotos de las capturas generadas sintéticamente (sin personas reales).</sub>

## Panel del anfitrión y cartel QR
<img src="mockups/fotoro/04-panel-y-cartel-qr.png" alt="Panel y cartel QR">

## Formatos y características

- 14 formatos entre A4 y A5: horizontal, vertical, tiras de 3 fotos, combos A–E (con marcos aleatorios) y versiones A5.
- Cola con reimpresión, pausa y alertas de papel o error.
- Marcos por categoría (`demo` incluida: Confeti, Minimal, Noche) y **marcos propios** en PNG transparente: `app/marcos/<id>_<h|v|t>.png`.
- Modo **A5 directo**: cada pedido A5 sale solo en media hoja, con el tamaño de papel forzado en el driver (Windows).
- Cartel QR imprimible (4 por hoja), modo oscuro, panel accesible desde el celular.
- Acceso remoto opcional por túnel; la clave se genera localmente y **nunca** se sube.

## Inicio rápido

```bash
cd app
python -m venv .venv && source .venv/bin/activate   # en Windows: INICIAR.bat
pip install -r requirements.txt
python app.py
```

Invitados `http://localhost:8000/` · Panel `http://localhost:8000/admin?pin=1234` · Cartel `http://localhost:8000/qr`.
Sin impresora real corre en **modo simulado**.

Personaliza el evento en `app/evento.json`:

```json
{ "evento": "Boda de Ana y Luis", "pin_admin": "4321", "categoria_activa": "demo", "tamanos": {"A4": true, "A5": true} }
```

## Seguridad

`ajustes.json` (clave remota), `fotos_fiesta/` (fotos de invitados) y `cloudflared.exe` están en `.gitignore`. No subas capturas con URLs de túnel.

## Autor

**By FOTORO** · [@n2_bazort](https://instagram.com/n2_bazort) · GitHub [@n3bazort](https://github.com/n3bazort) · Licencia [MIT](LICENSE).
