# Misión 7 · Calidad

## 1. Indicadores antes y después

**Prueba manual:** una persona compara a mano 5 registros (arroz, huevo y queso panela del proveedor B, por pieza, contra los del proveedor A, por kilo) con calculadora: convierte a precio por kilo, compara contra el precio anterior, decide si cambió más del 5 % y lo anota. Otra persona cronometra.
Cronometró: ⏳ *(nombre y equipo)*

| Indicador | Antes (a mano) | Después (automatizado) | Cómo se midió |
|---|---|---|---|
| Tiempo por operación (comparar y decidir 5 registros) | 15 min 28 s (928 s) | 9 s (procesa los 22 precios de los 3 proveedores) | Cronómetro del celular; el automatizado, con la duración total de la ejecución de las 22:13 en *Actions* |
| Errores (decisiones equivocadas de 5 registros) | 2 de 5 (huevo y queso panela) | 0 de 5 | Comparando contra los resultados correctos del correo de las 22:13 |
| **Propio del caso:** errores en los productos que se venden por pieza (la restricción) | 2 de 2 | 0 de 2 | Los 2 registros por pieza (huevo y queso panela del proveedor B) fueron justo los que salieron mal a mano |

**Lectura:** a mano, cada registro tomó en promedio 185.6 s (928 ÷ 5) y 40 % de las decisiones salieron mal; los errores se concentraron en los productos por pieza, que son los que requieren conversión. Automatizado, los 22 precios se procesan en 9 s sin errores.

## 2. Pruebas de cada requisito

| Prueba | Requisito | Datos de entrada | Esperado | Obtenido | Pasa |
|---|---|---|---|---|---|
| P1 | RF1 | `pruebas/dia1_normal` con la lista vacía (3 listas, 22 precios) | "Precios registrados por primera vez: 22" | Correo 21:55: "Precios registrados por primera vez: 22", 0 errores | ✅ |
| P2 | RF2 | Queso panela, proveedor B, $46.00 y $49.00 por pieza (0.4 kg) | $115.00 y $122.50 por kg | Correo 22:13: "queso panela (proveedor_b): de $115.00 a $122.50 por kg" | ✅ |
| P3 | RF3 | `pruebas/dia2_cambios` sobre la lista del día 1 | 3 alertas (arroz +7.14 %, queso +6.52 %, azúcar −8.47 %) | Correo 22:13: arroz +7.14 %, queso panela +6.52 %, azúcar −8.47 % | ✅ |
| P4 | RF3 | Frijol, proveedor A: $34.00 → $35.70 (exactamente 5 %) | No es alerta; aparece en "cambios menores" | Correo 22:13: "Cambios menores… frijol (proveedor_a): +5.00 %" | ✅ |
| P5 | RF4 | `pruebas/dia3_errores` (precio vacío, negativo, "treinta", "litro", producto desconocido, coca por kg) y sin lista del proveedor C | 7 errores reportados, el proceso termina en verde | Correo 22:01: "7 error(es)", los 7 listados; ejecución en verde | ✅ |
| P6 | RF4 | `pruebas/dia3_errores`: jamón proveedor B $36 → $40 por pieza | Alerta +11.11 % aplicada aunque hay errores | Correo 22:01: "jamon (proveedor_b): SUBIÓ +11.11 % de $144.00 a $160.00 por kg" | ✅ |
| P7 | RF4 | Se borra `entrada/proveedor_c.csv` | Error "no llegó su lista" y sigue con A y B | Correo 22:00: "proveedor_c: no llegó su lista", ejecución en verde | ✅ |
| P8 | RF3 | `pruebas/dia1_normal` sobre precios más altos | Detecta también bajadas mayores al 5 % | Correo 22:11: arroz −6.67 %, queso −6.12 %, jamón −10.00 % | ✅ |
| P9 | RF5 | Cualquier ejecución con cambios | Commit de `github-actions[bot]` en `datos/lista_precios.csv` | ⏳ *(revisar historial del archivo)* | ⏳ |
| P10 | RF6 | Cualquier ejecución | Correo recibido por el dueño | Correos recibidos a las 21:55, 22:00, 22:01, 22:11 y 22:13 | ✅ |
| P11 | RF7 | `pruebas/dia1_normal` | "arroz: proveedor_c a $27.50 por kg" | Correo 22:11: "arroz: proveedor_c a $27.50 por kg" | ✅ |
| P12 | RNF1 | Ejecución programada de las 7:00 a.m. con la computadora apagada | Ejecución `schedule` en verde en *Actions* | ⏳ | ⏳ |
| P13 | RNF2 | Buscar la contraseña de aplicación en el repositorio | 0 resultados | ⏳ | ⏳ |
| P14 | RNF3 | Ejecución de las 22:13 | Duración total menor a 2 min | 9 s | ✅ |

**Error de prueba propio:** al hacer las pruebas se subió por accidente la carpeta completa `dia2_cambios` dentro de `entrada/`. El programa la ignoró (solo lee `proveedor_a.csv`, `_b` y `_c`) y se borró la carpeta. Aprendizaje: cada commit en `entrada/` dispara el flujo, así que los 3 archivos de un día se suben juntos en un solo commit.

## 3. Revisión de código

Revisó: ⏳ *(nombre y equipo que revisó el código)*

| Revisión | Sí / No | Dónde (archivo y línea) | Commit de la corrección |
|---|---|---|---|
| Hay lógica repetida en dos o más lugares | No. La limpieza de texto está en una sola función (`normalizar`) y la conversión en un solo método (`convertir_a_base`) | — | — |
| Hay archivos o código que no se usan | Sí: los atributos `precio_original` y `unidad` de `PrecioProveedor` se guardaban pero nunca se leían | `flujo/comparar_precios.py`, clase `PrecioProveedor` (líneas 67 a 71) | ⏳ *(commit "Quita atributos que no se usan")* |
| Las versiones del archivo coinciden con la ficha del stack | Sí, había un error: se fijó Python 3.12.10, que no existe para Ubuntu 26.04 y el flujo falló | `flujo/version-python.txt`, línea 1 | ⏳ *(commit "Corrige versión de Python…")* |
| Hay páginas web, HTML o archivos de interfaz que el proyecto no pide | No | — | — |
| Hay contraseñas o datos fijos escritos dentro del código | No hay contraseñas (están en GitHub Secrets). Los nombres de los 3 proveedores y el servidor de Gmail son constantes del caso; los proveedores están juntos al inicio del archivo | `flujo/comparar_precios.py`, líneas 29 y 265 | — |

**Otras correcciones encontradas al probar:**

| Problema | Dónde | Corrección | Commit |
|---|---|---|---|
| El correo fallaba con `Connection unexpectedly closed`: el secreto `CORREO_CLAVE` tenía una contraseña equivocada (no era la contraseña de aplicación de Gmail) | Secreto `CORREO_CLAVE` | Se generó la contraseña de aplicación de Gmail y se reemplazó el secreto | — (no cambia el código) |
| Los secretos podían traer espacios o saltos de línea al pegarlos | `flujo/comparar_precios.py`, método `Reporte.enviar()` | Se agregó `.strip()` y se quitan los espacios de la clave | ⏳ |
