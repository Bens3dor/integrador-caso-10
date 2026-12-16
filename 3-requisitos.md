# Misión 3 · Requisitos

Los datos de prueba están en la carpeta [`pruebas/`](pruebas/): `dia1_normal`, `dia2_cambios` y `dia3_errores`.

## Requisitos funcionales

| ID | Requisito | Se cumple si… | Prioridad |
|---|---|---|---|
| RF1 | El sistema lee cada mañana las listas de los 3 proveedores (CSV en `entrada/`) | Con los 3 archivos de `dia1_normal` (22 precios), el reporte dice "Precios registrados por primera vez: 22" | Debe |
| RF2 | **Restricción del caso:** el sistema convierte los precios por pieza y por kilo a la misma unidad antes de comparar | Queso panela del proveedor B a $46.00 la pieza (0.4 kg) aparece en la lista como $115.00 por kg | Debe |
| RF3 | El sistema detecta los cambios de precio **mayores** al 5 % contra el precio anterior | Con `dia2_cambios` reporta 3 alertas (arroz +7.14 %, queso +6.52 %, azúcar −8.47 %) y el frijol (+5.00 % exacto) **no** es alerta. Con `dia5_limites`, $200.00 → $210.01 (+5.005 %) **sí** es alerta | Debe |
| RF4 | El sistema valida cada fila y reporta las que traen errores, sin detenerse | Con `dia3_errores` reporta 7 errores y aun así aplica el cambio válido del jamón (+11.11 %). Con `dia5_limites` rechaza los 5 precios `nan`, `inf`, `1e309`, `NaN` y `-inf` | Debe |
| RF5 | El sistema actualiza la lista de precios de la distribuidora | Después de cada ejecución, `datos/lista_precios.csv` tiene un commit de `github-actions[bot]` con los precios nuevos | Debe |
| RF6 | El sistema envía al dueño un correo con cambios y errores | El correo llega al buzón del dueño con el asunto "Precios de proveedores …: N cambio(s) …, M error(es)" | Debe |
| RF7 | *(Cambio pedido por el cliente en la revisión 2)* El reporte indica el proveedor más barato por producto | Con `dia1_normal` el correo dice "arroz: proveedor_c a $27.50 por kg". Con `dia5_limites` solo recomienda precios válidos recibidos ese día: los productos con error o que no llegaron se muestran como históricos | Debería |

## Requisitos no funcionales

| ID | Requisito | Se cumple si… | Prioridad |
|---|---|---|---|
| RNF1 | Corre en la nube, sin que una computadora esté encendida ni una persona intervenga | En *Actions* aparece una ejecución con disparador `schedule` (7:00 a.m.) o `push` terminada en verde con la computadora apagada | Debe |
| RNF2 | Las contraseñas no están en el repositorio | Buscar en el repositorio la contraseña de aplicación o "CORREO_CLAVE =" no encuentra ningún valor; solo existe en *Settings → Secrets* | Debe |
| RNF3 | El proceso completo tarda menos de 2 minutos | La duración total de la ejecución en *Actions* es menor a 2 min | Debería |
