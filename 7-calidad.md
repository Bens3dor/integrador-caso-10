# Misión 7 · Calidad

## 1. Indicadores antes y después

**Prueba manual:** una persona compara a mano 5 registros (arroz, huevo y queso panela del proveedor B, por pieza, contra los del proveedor A, por kilo) con calculadora: convierte a precio por kilo, compara contra el precio anterior, decide si cambió más del 5 % y lo anota. Otra persona cronometra.
Cronometró:  *(Jesus Ortega y equipo)*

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
| P9 | RF5 | Cualquier ejecución con cambios | Commit de `github-actions[bot]` en `datos/lista_precios.csv` | Historial del archivo: commits `37ed9f6` (15 dic), `dace351` y `eb75b84` (16 dic) de `github-actions[bot]` | ✅ |
| P10 | RF6 | Cualquier ejecución | Correo recibido por el dueño | Correos recibidos a las 21:55, 22:00, 22:01, 22:11 y 22:13 | ✅ |
| P11 | RF7 | `pruebas/dia1_normal` | "arroz: proveedor_c a $27.50 por kg" | Correo 22:11: "arroz: proveedor_c a $27.50 por kg" | ✅ |
| P12 | RNF1 | Ejecución programada de las 7:00 a.m. con la computadora apagada | Ejecución `schedule` en verde en *Actions* | Ejecución `49734429135`, disparador `schedule`, terminada en verde (16 dic, 12 s), sin ninguna computadora encendida ni intervención. GitHub retrasa los `schedule` en horas de mucha carga, por eso la hora registrada no es exactamente las 7:00 | ✅ |
| P13 | RNF2 | Buscar la contraseña de aplicación en el repositorio | 0 resultados | `git grep` de `CORREO_CLAVE` solo encuentra `${{ secrets.CORREO_CLAVE }}` (`precios.yml`) y `os.environ.get("CORREO_CLAVE")` (`comparar_precios.py`). La búsqueda en el historial completo (`git log --all -p`, 73 commits) de `CORREO_CLAVE =` y del formato de contraseña de aplicación (4 grupos de 4 letras) no encontró ningún valor | ✅ |
| P14 | RNF3 | Ejecución de las 22:13 | Duración total menor a 2 min | 9 s | ✅ |

### Pruebas de regresión y valores límite (después de las observaciones del docente)

Se corrigieron tres hallazgos del docente: H1 (se recomendaban precios de otro día), H2 (el porcentaje se redondeaba antes de compararlo con el 5 %) y H3 (se aceptaban precios `nan` e `inf`). Para probarlos se agregaron `pruebas/dia4_base` (precios conocidos) y `pruebas/dia5_limites` (valores límite), que se subieron a `entrada/` en ese orden.

| Prueba | Requisito | Datos de entrada | Esperado | Obtenido | Pasa |
|---|---|---|---|---|---|
| P15 | RF3 | `dia5_limites`: jamón, proveedor A, $200.00 → $210.01 (+5.005 %) | Es alerta, aunque redondeado parezca 5.00 % | Ejecución `49786880845`: "jamon (proveedor_a): SUBIÓ +5.005 % de $200.00 a $210.01 por kg" | ✅ |
| P16 | RF3 | `dia5_limites`: frijol A $34.00 → $35.70 (+5 % exacto) y arroz A $30.00 → $28.50 (−5 % exacto) | No son alerta | Ejecución `49786880845`: "Cambios menores… arroz −5.00 %, frijol +5.00 %" | ✅ |
| P17 | RF4 | `dia5_limites`: precios `nan`, `inf`, `1e309`, `NaN` y `-inf` | 5 errores "no es un número finito"; no se guardan | Ejecución `49786880845`: "5 error(es)", los 5 listados; ejecución en verde | ✅ |
| P18 | RF7 | `dia5_limites`: frijol B y queso A/B con error; coca cola no viene en la lista de B | No se recomiendan precios de otro día | Ejecución `49786880845`: frijol → proveedor_c $34.44 (no B $33.33); coca cola → proveedor_a $18.00 (no B $17.50); queso panela aparece en "SIN PRECIO VÁLIDO HOY … HISTÓRICO" | ✅ |
| P19 | RF1–RF4, RF7 | Regresión: `dia1_normal` → `dia2_cambios` → `dia3_errores` con el código corregido | Los mismos resultados de P1, P3, P4, P5, P6 y P11 | 22 nuevos; 3 alertas (+7.14 %, +6.52 %, −8.47 %); frijol +5.00 % sin alerta; 7 errores; jamón +11.11 %; arroz proveedor_c $27.50 | ✅ |

La ejecución `49786739791` (`dia4_base`) dejó los precios conocidos que usan P15 a P18.

**Error de prueba propio:** al hacer las pruebas se subió por accidente la carpeta completa `dia2_cambios` dentro de `entrada/`. El programa la ignoró (solo lee `proveedor_a.csv`, `_b` y `_c`) y se borró la carpeta. Aprendizaje: cada commit en `entrada/` dispara el flujo, así que los 3 archivos de un día se suben juntos en un solo commit.

## 3. Revisión de código

Revisó:  *(Jesus Ortega JB)*

| Revisión | Sí / No | Dónde (archivo y línea) | Commit de la corrección |
|---|---|---|---|
| Hay lógica repetida en dos o más lugares | No. La limpieza de texto está en una sola función (`normalizar`) y la conversión en un solo método (`convertir_a_base`) | — | — |
| Hay archivos o código que no se usan | Sí: los atributos `precio_original` y `unidad` de `PrecioProveedor` se guardaban pero nunca se leían | `flujo/comparar_precios.py`, clase `PrecioProveedor` (líneas 67 a 71) | `194c4fc` |
| Las versiones del archivo coinciden con la ficha del stack | Sí, había un error: se fijó Python 3.12.10, que no existe para Ubuntu 26.04 y el flujo falló | `flujo/version-python.txt`, línea 1 | `b4227fa` |
| Hay páginas web, HTML o archivos de interfaz que el proyecto no pide | No | — | — |
| Hay contraseñas o datos fijos escritos dentro del código | No hay contraseñas (están en GitHub Secrets). Los nombres de los 3 proveedores y el servidor de Gmail son constantes del caso; los proveedores están juntos al inicio del archivo | `flujo/comparar_precios.py`, líneas 29 y 265 | — |

**Otras correcciones encontradas al probar:**

| Problema | Dónde | Corrección | Commit |
|---|---|---|---|
| El correo fallaba con `Connection unexpectedly closed`: el secreto `CORREO_CLAVE` tenía una contraseña equivocada (no era la contraseña de aplicación de Gmail) | Secreto `CORREO_CLAVE` | Se generó la contraseña de aplicación de Gmail y se reemplazó el secreto | — (no cambia el código) |
| Los secretos podían traer espacios o saltos de línea al pegarlos | `flujo/comparar_precios.py`, método `Reporte.enviar()` | Se agregó `.strip()` y se quitan los espacios de la clave | `54fc23c` |

**Correcciones por las observaciones del docente:**

| Hallazgo | Dónde | Corrección | Commit |
|---|---|---|---|
| H2 · El porcentaje se redondeaba a 2 decimales antes de compararlo con el 5 % (200 → 210.01 no era alerta) | `Cambio.__init__` y `es_alerta()` | Se calcula con `Decimal` y se compara sin redondear | `a16c8ce` |
| H2 · El correo mostraba +5.00 % en una alerta de +5.005 % | `Reporte.texto_porcentaje()` | Se redondea solo al mostrar; 3 decimales si el valor parecería igual al umbral | `f30dbf6` |
| H3 · `float()` aceptaba `nan` e `inf` como precios | `validar_fila()` | Se valida con `math.isfinite()` | `1f9e954` |
| H1 · Se recomendaban precios de otro día cuando hoy la fila traía error | `ListaMaestra.mejor_proveedor()` y `main()` | Solo se comparan los precios válidos de esta ejecución; los demás se muestran como históricos | `1ba7935` |
