# Modelo de negocio de Printo

## El problema
- **Ciber:** una impresora, cientos de chats de WhatsApp, cobros al apuro y filas en hora pico.
- **Estudiante:** entrega a las 8:00, llega a las 7:30 y hay 14 personas delante.

## La propuesta
Printo conecta a los dos con un flujo sin fila:

1. El cliente **sube** su PDF o la foto de su cédula (frente y reverso en una sola hoja, enderezada automáticamente).
2. **Elige las páginas** y ve el precio exacto (color solo donde hay color).
3. **Paga** el monto exacto con Deuna (código del ciber) y sube el comprobante.
4. Recibe un **código de retiro de 4 dígitos**.
5. El pedido llega al panel del ciber ya pagado y ordenado; se imprime solo con una **portada** (código + nombre del cliente).
6. El cliente retira y el ciber solo entrega.

## Quién paga qué
| Actor | Paga | A quién |
|---|---|---|
| Estudiante | Precio por hoja que **fija cada ciber** | Al ciber (Deuna) |
| Ciber | **$30 al mes** (suscripción) | A Printo |
| Printo | — | Primer mes gratis |

> Primer mes gratis; luego **$30/mes por ciber**.

## Verificación de pagos (piloto)
- Fase 1: código Deuna del ciber + comprobante subido por el cliente, revisado en el panel.
- Fase 2: confirmación automática leyendo el correo de notificación del banco.

## Nicho de entrada
Cibers y copiadoras cerca de universidades, donde la hora pico es predecible (7:00–8:00 y semanas de entregas).

## Métricas a validar
- Tiempo medio de espera antes/después.
- Hojas impresas por ciber por día.
- % de pedidos pagados sin intervención manual.
- Retención del ciber después del mes gratis (ingreso recurrente: $30 × cibers activos).
