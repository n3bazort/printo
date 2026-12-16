# posiciones de los tableros nuevos y notas con variantes de frases (se ejecuta dentro de gen.py)
for i, f in enumerate(["Foto-1-Desde-clase.dc.html", "Foto-2-Retiro.dc.html", "Foto-3-Mas-cafe.dc.html"]):
    put(f, 1160 * i, 0, "fotos")
for i, f in enumerate(["Negocio-1-Bodega-de-PDFs.dc.html", "Negocio-4-El-PDF-de-Maria.dc.html", "Negocio-6-Busqueda.dc.html", "Negocio-2-Hora-pico.dc.html"]):
    put(f, 1160 * i, 1080 + 420, "fotos")
for i, f in enumerate(["Negocio-3-Cafe.dc.html", "Negocio-5-Entrega.dc.html", "Foto-4-Dueno-ciber.dc.html"]):
    put(f, 1160 * i, 2 * (1080 + 120) + 300, "fotos")
for i, f in enumerate(["Nicho-Medicina.dc.html", "Nicho-Biologia.dc.html", "Nicho-Arquitectura.dc.html", "Nicho-Enfermeria.dc.html", "Nicho-Derecho.dc.html", "Nicho-Odontologia.dc.html", "Nicho-Ingenieria.dc.html"]):
    put(f, 1160 * i, 0, "nichos")
for i in range(4):
    put(f"Story-Vale-{i+1}.dc.html", 1160 * i, 0, "historias")
yc = 1350 + 420
for i in range(3):
    put(f"Story-Ciber-{i+1}.dc.html", 1160 * i, yc, "historias")

V = {
 "Medicina": ["¿Estudias medicina? Imprime tus láminas de anatomía sin hacer fila.",
   "Eres de medicina y necesitas tu atlas a color: mándalo desde el hospital y retíralo de camino.",
   "Tus casos clínicos impresos antes del pase de visita.",
   "Anato, fisio, farmaco: tú estudias, Printo imprime.",
   "Del turno a la clase sin pasar por la fila del ciber.",
   "El corazón a color, la fila en cero.",
   "Solo las páginas del atlas que vas a usar. Pagas solo esas."],
 "Biología": ["¿Biología? Tus diagramas de células impresos antes del laboratorio.",
   "Mitosis, meiosis y cero fila.",
   "Tu informe de laboratorio listo antes de la práctica.",
   "Del microscopio a la impresora sin hacer cola.",
   "El ciclo de Krebs a color, pagando solo esas páginas.",
   "Eres de biología y tus guías no esperan: mándalas desde el lab."],
 "Arquitectura": ["¿Arquitectura? Tus láminas listas antes de la entrega.",
   "Cinco noches sin dormir no merecen una hora de fila.",
   "La maqueta la haces tú; la impresión, Printo.",
   "Plantas, cortes y fachadas: mándalos y solo retira.",
   "Entrega a las 9, láminas impresas a las 8:45. Sin cola.",
   "Eres de arqui y el ciber tiene fila: tú no.",
   "OJO: la app hoy imprime A4. Planos A3 o más grandes solo si el ciber ofrece ese tamaño."],
 "Enfermería": ["¿Enfermería? Tus guías de práctica impresas antes del turno.",
   "Del turno al aula con tus hojas listas.",
   "Kárdex, PAE y casos clínicos: impresos sin fila.",
   "Tú cuidas pacientes; nosotros cuidamos tu tiempo.",
   "Eres de enfermería y tu tiempo vale más que una fila.",
   "Tu carpeta de prácticas lista, sin perder el bus."],
}
NOTAS = {
 "f1": {"x": 0, "y": -300, "text": "Creativos con foto · estudiantes", "kind": "title1", "maxW": 3400, "page": "fotos"},
 "f2": {"x": 0, "y": 1080 + 420 - 300, "text": "Creativos con foto · dueños de cibers (el caos de los chats)", "kind": "title1", "maxW": 4560, "page": "fotos"},
 "n1": {"x": 0, "y": -300, "text": "Nichos por carrera", "kind": "title1", "maxW": 4560, "page": "nichos"},
 "s1": {"x": 0, "y": -300, "text": "Storytelling · La mañana de Vale (carrusel)", "kind": "title1", "maxW": 4560, "page": "historias"},
 "s2": {"x": 0, "y": yc - 300, "text": "Storytelling · El lunes de Don Carlos (para cibers)", "kind": "title1", "maxW": 3400, "page": "historias"},
}
for i, (k, lst) in enumerate(V.items()):
    NOTAS[f"v{i}"] = {"x": 1160 * i, "y": 1350 + 120, "w": 1080, "size": "l", "fill": "yellow" if False else "orange",
                      "page": "nichos", "text": f"Variantes de frases · {k}\n\n" + "\n".join("• " + t for t in lst)}
NOTAS["v9"] = {"x": 0, "y": 1350 + 120 + 1600, "w": 2240, "size": "l", "fill": "blue", "page": "nichos",
               "text": "Plantilla para cualquier carrera\n\n• Eres estudiante de [CARRERA] y necesitas imprimir tu [DOCUMENTO] sin hacer fila.\n• ¿Estudias [CARRERA]? Tu [DOCUMENTO], impreso antes de [MOMENTO].\n• [DOCUMENTO] a color, solo las páginas que usas.\n• De [LUGAR] al ciber, sin pasar por la fila.\n\nOtras carreras para probar: Derecho (códigos y leyes), Odontología (atlas), Ingeniería (informes y guías), Diseño (portafolios), Contabilidad (balances)."}
