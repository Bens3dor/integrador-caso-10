# Misión 6 · Prueba de funcionamiento

## Diagrama del flujo

```mermaid
flowchart TD
    D0["0. Disparador<br/>⏰ 7:00 a.m. diario · 📄 lista nueva en entrada/ · ▶ Run workflow"]
    P1["1. Leer las 3 listas<br/>entrada/proveedor_a.csv, _b, _c"]
    F{"¿Llegó la lista<br/>del proveedor?"}
    P2{"2. ¿La fila es válida?<br/>producto en catálogo, precio número finito > 0,<br/>unidad kg o pieza"}
    E["Se anota como ERROR<br/>y se sigue con la siguiente fila"]
    P3["3. Convertir a unidad base<br/>pieza → kg con catalogo.csv<br/>(restricción del caso)"]
    P4["4. Comparar contra el precio anterior<br/>datos/lista_precios.csv"]
    P5{"5. ¿Cambio mayor al 5 %?<br/>(cálculo decimal exacto, sin redondear)"}
    A["Alerta"]
    M["Cambio menor<br/>(o precio nuevo)"]
    P6["6. Proveedor más barato por producto<br/>solo con precios válidos de hoy<br/>(cambio del cliente)"]
    P7["7. Enviar correo al dueño<br/>alertas + errores + más barato"]
    P8["8. Guardar lista_precios.csv<br/>con un commit automático"]

    D0 --> P1 --> F
    F -- No --> E
    F -- Sí --> P2
    P2 -- No --> E
    P2 -- Sí --> P3 --> P4 --> P5
    P5 -- Sí --> A --> P6
    P5 -- No --> M --> P6
    E --> P6
    P6 --> P7 --> P8
```

Si el correo falla (paso 7), el paso 8 no se ejecuta: la lista no se actualiza y los cambios se vuelven a detectar en la siguiente ejecución.

## Dónde está cada pieza

| Archivo | Qué es |
|---|---|
| [`.github/workflows/precios.yml`](.github/workflows/precios.yml) | El flujo de GitHub Actions: disparadores y pasos. GitHub exige que viva en esa carpeta |
| [`flujo/comparar_precios.py`](flujo/comparar_precios.py) | El programa que hace los pasos 1 a 8 |
| [`flujo/version-python.txt`](flujo/version-python.txt) | Archivo de versiones: Python 3.14.10 |
| [`datos/catalogo.csv`](datos/catalogo.csv) | Productos, unidad base y kg por pieza |
| `datos/lista_precios.csv` | Lista de precios de la distribuidora; la crea y actualiza el sistema |
| [`entrada/`](entrada/) | Las listas que mandan los proveedores |
| [`pruebas/`](pruebas/) | Datos de prueba: día normal, día con cambios y día con errores |

## Cambio pedido por el cliente (revisión 2)

> "Además de los cambios, quiero que el correo me diga qué proveedor es el más barato hoy para cada producto."

Se agregó el método `ListaMaestra.mejor_proveedor()` y la sección "PROVEEDOR MÁS BARATO HOY" del reporte (requisito RF7). Solo es posible porque antes todos los precios se convierten a la misma unidad. Solo se comparan los precios válidos recibidos en esa ejecución; si un producto no tiene precio válido ese día, el correo muestra su último precio como histórico y no lo recomienda.

## Cómo se prueba

1. **Día normal:** subir los 3 archivos de `pruebas/dia1_normal/` a `entrada/`.
2. **Día con cambios:** subir los 3 archivos de `pruebas/dia2_cambios/` a `entrada/`.
3. **Día con errores:** borrar `entrada/proveedor_c.csv` y subir los 2 archivos de `pruebas/dia3_errores/`.
4. **Base conocida:** subir los 3 archivos de `pruebas/dia4_base/`.
5. **Valores límite:** subir los 3 archivos de `pruebas/dia5_limites/` (+5.005 %, ±5 % exacto, precios `nan` e `inf`, productos con error).

Al subir los archivos, el flujo se dispara solo (disparador `push`). Resultados en [7-calidad.md](7-calidad.md).

**Prueba local sin enviar correo** (opcional): `python flujo/comparar_precios.py --sin-correo`

## Video

[Video de 2 minutos]([https://drive.google.com/file/d/1V_MJ1T9X_tdqTPOR-cSAC4FMJGz5cmXy/view?usp=drive_link](https://drive.google.com/file/d/1V_MJ1T9X_tdqTPOR-cSAC4FMJGz5cmXy/view?usp=sharing)): se muestra el disparo, no se toca nada y se enseña el correo y la lista actualizada.
