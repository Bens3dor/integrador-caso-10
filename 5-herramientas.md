# Misión 5 · Las herramientas

## 1. Comparación de 3 opciones

- **Opción A:** Python + GitHub Actions *(catálogo, útil para el caso 10)*
- **Opción B:** Google Apps Script + Google Sheets *(catálogo, útil para el caso 10)*
- **Opción C:** Zapier *(catálogo; el docente la indica como opción descartada)*

Calificación del 1 al 5, multiplicada por el peso.

| Criterio | Peso | A: Python + GitHub Actions | B: Apps Script + Sheets | C: Zapier |
|---|---|---|---|---|
| Cumple la restricción del caso (kilo vs pieza) | 3 | 5 → 15 | 5 → 15 | 2 → 6 (solo 2 pasos gratis: no alcanza para convertir y comparar) |
| Corre en la nube, sin mi computadora encendida | 3 | 5 → 15 | 5 → 15 | 5 → 15 |
| Tiene el disparador que necesito (hora y archivo nuevo) | 3 | 5 → 15 (hora, archivo subido y botón) | 4 → 12 (hora fácil; archivo nuevo requiere más configuración) | 3 → 9 |
| La sé usar o aprender en el tiempo del proyecto | 2 | 4 → 8 (Python lo vimos en la carrera) | 3 → 6 (JavaScript menos practicado; clasp requiere Node.js) | 4 → 8 |
| Es gratis o su versión de prueba alcanza | 1 | 5 → 5 (repositorio público) | 5 → 5 | 2 → 2 (100 tareas al mes) |
| Se puede exportar y guardar en el repositorio | 1 | 5 → 5 (el código ya vive en GitHub) | 3 → 3 (con clasp) | 1 → 1 (no se exporta a GitHub) |
| **Propio del caso:** conserva la lista de ayer para comparar | 2 | 4 → 8 (CSV guardado con commit) | 5 → 10 (la hoja de cálculo se conserva sola) | 2 → 4 |
| **Total ponderado (máx. 75)** | | **71** | **66** | **45** |

**Elegimos la opción A.** La opción B cumplía casi igual, pero A no requiere instalar nada (todo se hace en github.com), el código y el flujo viven directamente en el repositorio y tiene los tres disparadores que necesita el caso. Zapier queda descartada porque su plan gratuito no permite los pasos que necesita el proceso.

## 2. Ficha del stack

Versiones tomadas del registro (*log*) de la ejecución en *Actions*, no copiadas de internet.

| Pieza | Tipo | Versión exacta | Qué hace en mi proyecto | Qué otra opción descarté y por qué |
|---|---|---|---|---|
| Python | Lenguaje de programación | 3.14.10 (fijada en `flujo/version-python.txt`) | Lee las listas, valida, convierte unidades, compara y arma el reporte | JavaScript (Apps Script): lo domino menos |
| GitHub Actions | Servicio o API | Ejecutor `ubuntu-latest` = Ubuntu 26.04 | Ejecuta el programa en la nube a la hora programada o cuando llega una lista | Make: tiene menos créditos gratis y no guarda el código en GitHub directamente |
| actions/checkout | Librería | v5 (fijada en `precios.yml`) | Descarga el repositorio en el servidor antes de correr | Clonar a mano con comandos git: más líneas que explicar |
| actions/setup-python | Librería | v6 (fijada en `precios.yml`) | Instala la versión exacta de Python | Usar el Python que traiga el servidor: la versión podría cambiar sin aviso |
| csv (biblioteca estándar) | Librería | Incluida en Python 3.14.10 | Lee y escribe los archivos CSV | pandas: es más pesada y hay que instalarla; no la necesito |
| smtplib y email (biblioteca estándar) | Librería | Incluidas en Python 3.14.10 | Arma y envía el correo al dueño | Bot de Telegram: requiere crear un bot y el dueño ya usa correo |
| decimal (biblioteca estándar) | Librería | Incluida en Python 3.14.10 | Calcula el porcentaje de cambio con aritmética decimal exacta, para decidir sin errores de redondeo si supera el 5 % | float: 34.00 → 35.70 da 5.000000000000009 % y marcaría como alerta un cambio de 5 % exacto |
| math (biblioteca estándar) | Librería | Incluida en Python 3.14.10 | `math.isfinite()` rechaza precios `nan` o `inf`, que `float()` sí acepta | Comparar el texto contra "nan" o "inf": no detecta variantes como "1e309" |
| zoneinfo (biblioteca estándar) | Librería | Incluida en Python 3.14.10 | Pone la fecha y hora de México en el reporte | Hora UTC del servidor: confundiría al dueño |
| Gmail (SMTP) | Servicio o API | smtp.gmail.com, puerto 465 | Entrega el correo al dueño | Outlook: no tengo cuenta configurada |
| Git | Herramienta sin código | 2.56.1 (registro del paso "1. Descargar el repositorio", línea `git version 2.56.1`) | Guarda la lista actualizada con un commit automático | Google Sheets: agregaría otro servicio y otra credencial |
| CSV | Formato de datos | — | Listas de proveedores, catálogo y lista maestra | Excel (.xlsx): necesitaría la librería openpyxl |
| YAML | Formato de datos | — | Archivo `precios.yml` que define el flujo de Actions | — (es el formato que exige GitHub Actions) |

## 3. Decisiones de diseño

| Decisión | Opciones | Elegimos | Consecuencia |
|---|---|---|---|
| Dónde guardar la lista de precios de la distribuidora | Google Sheets, CSV en el repositorio con commit, SQLite | CSV en el repositorio con commit | Cada cambio queda en el historial de GitHub y no hay otra credencial; si la lista crece a miles de productos convendría una base de datos |
| Cómo resolver la restricción kilo vs pieza | Convertir todo a pieza, convertir todo a kilo, tabla de equivalencias por proveedor | Catálogo con unidad base por producto y "kg por pieza" | Un solo archivo que el dueño entiende; si dos proveedores venden piezas de distinto peso hay que darlas de alta como productos distintos (ej. "queso panela 400 g") |
| Qué hacer primero: avisar o guardar | Guardar la lista y luego avisar, o avisar y luego guardar | Avisar primero y guardar después | Si el correo falla, la lista no se actualiza y mañana se vuelven a detectar los cambios (no se pierden alertas); si fallara solo el commit, el dueño podría recibir el mismo aviso dos veces |
