<div align="center">

<img src="brand/printo/printo-logo-azul.svg" alt="printo" height="90">

### Imprime sin fila.

Plataforma para que **estudiantes** suban, paguen y retiren sus impresiones, y para que los **cibers** reciban pedidos ya pagados, ordenados y listos para imprimir.

![estado](https://img.shields.io/badge/estado-prototipo%20%2B%20dise%C3%B1o-2442F0)
![python](https://img.shields.io/badge/python-3.10%2B-0E1433)
![licencia](https://img.shields.io/badge/licencia-MIT-0E9F5E)

<a href="animation/printo-modelo-de-negocio.mp4"><img src="animation/printo-modelo-de-negocio.gif" alt="Animación del modelo de negocio (clic para ver el video con voz)" width="720"></a>

<sub>▶ Haz clic en la animación para ver el <b>video completo con narración</b> (58 s).</sub>

</div>

---

## ¿De qué va?

En las zonas universitarias pasa lo mismo cada semana: el ciber tiene **una impresora y 200 chats**, y el estudiante llega a las 7:30 para entregar a las 8:00 y encuentra **14 personas en fila**.

**Printo** elimina la fila:

1. 📄 **Sube** tu PDF o la foto de tu cédula.
2. ✅ **Elige las páginas** y ve el precio exacto.
3. 💸 **Paga con Deuna** el monto exacto y sube el comprobante.
4. 🔢 Recibe un **código de 4 dígitos**.
5. 🖨️ El pedido llega **pagado y ordenado** al ciber y se imprime solo, con una portada (código + nombre).
6. 🎒 Pasas, dices tu código y te vas.

## Identidad de marca

<img src="mockups/01-identidad-printo.png" alt="Identidad de marca de Printo">

| Color | Hex |
|---|---|
| Azul Printo | `#2442F0` |
| Tinta | `#0E1433` |
| Papel | `#F6F3EC` |
| Amarillo resaltador | `#FFD23F` |
| Verde listo | `#0E9F5E` |
| Coral urgente | `#FF5C39` |

Tipografías: **Bricolage Grotesque** (títulos) y **DM Sans** (texto). Tokens en [`brand/printo/tokens.json`](brand/printo/tokens.json).

## Mockups por secciones

### 1 · La app del estudiante
<img src="mockups/02-app-estudiante.png" alt="App del estudiante: sube, elige, paga, retira">

### 2 · El panel del ciber
<img src="mockups/03-panel-del-ciber.png" alt="Panel del ciber">

### 3 · Lo que se imprime y lo que se pega
<img src="mockups/04-impresos-y-qr.png" alt="Portada de impresión, cartel QR y stickers">

### 4 · El modelo de negocio en una hoja
<img src="mockups/05-modelo-de-negocio.png" alt="Modelo de negocio">

### 5 · Feed de Instagram

<img src="mockups/feed/vista_feed_v2.png" alt="Vista del feed de Instagram de printo.ec">

### 6 · Fotografías de campaña

Imágenes generadas con IA para redes y anuncios (estudiantes, cibers, filas, retiro de impresiones) en [`assets/fotos-marketing/`](assets/fotos-marketing).

<p>
<img src="assets/fotos-marketing/b2_fila.jpg" width="32%"> <img src="assets/fotos-marketing/f2_retiro.jpg" width="32%"> <img src="assets/fotos-marketing/f4_ciber.jpg" width="32%">
</p>

## Modelo de negocio

- **El estudiante** paga solo lo que imprime, al precio por hoja que fija cada ciber.
- **El ciber** recibe pedidos pagados y ordenados; no persigue chats ni cobra al apuro.
- **Printo** cobra una **suscripción de $30/mes por ciber** (primer mes gratis).

Detalle en [`docs/modelo-de-negocio.md`](docs/modelo-de-negocio.md) y estado en [`docs/roadmap.md`](docs/roadmap.md).

## Qué hay hoy en el código

La carpeta [`app/`](app) contiene el **motor de impresión** que sirve de base: servidor FastAPI con cola de pedidos, composición de hojas A4/A5, vista previa, panel de administración, cartel QR e impresión en Windows. Las funciones propias de Printo (PDF, precios, Deuna, portada con código) están en el [roadmap](docs/roadmap.md).

```bash
cd app
python -m venv .venv && source .venv/bin/activate   # en Windows: INICIAR.bat
pip install -r requirements.txt
python app.py        # http://localhost:8000  ·  admin: /admin?pin=1234
```

Sin impresora conectada corre en **modo simulado**.

## Variante para eventos: Fotoro

El mismo motor, pensado para fiestas (invitados que escanean un QR e imprimen fotos con marcos), vive en la rama **[`fotoro-eventos`](../../tree/fotoro-eventos)** con su propio README, marcos de ejemplo y mockups.

## Estructura

```
printo/
├── README.md
├── LICENSE
├── animation/   # animación del modelo (MP4 + GIF)
├── assets/      # fotografías de campaña (generadas con IA)
├── brand/       # logos SVG (incl. variantes v2) y tokens de diseño
├── tools/       # scripts que generan los diseños del feed
├── docs/        # modelo de negocio y roadmap
├── mockups/     # identidad, app, panel, impresos, modelo
└── app/         # motor de impresión (FastAPI)
```

## Seguridad

Este repositorio **no** incluye credenciales, claves de túnel ni fotos de usuarios. `ajustes.json`, `fotos_fiesta/` y los binarios de túnel están en `.gitignore`. Si usas un túnel para exponer el panel, la clave se genera localmente en `ajustes.json`.

## Autor

Hecho por **Dilian Josué Bazurto García** · [@n3bazort](https://github.com/n3bazort) · Instagram [@n2_bazort](https://instagram.com/n2_bazort)

Licencia [MIT](LICENSE).
