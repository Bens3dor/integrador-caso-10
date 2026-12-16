# Misión 4 · Los planos

## Diagrama de casos de uso

Mermaid no tiene un tipo "casos de uso", así que se dibuja con un diagrama de flujo: los actores a los lados y los casos de uso (óvalos) dentro del sistema.

```mermaid
flowchart LR
    prov["🧑 Proveedor<br/>(A, B, C)"]
    reloj["⏰ Reloj de GitHub Actions<br/>(sistema externo)"]
    duenio["🧑 Dueño de la distribuidora"]
    gmail["✉️ Gmail<br/>(sistema externo)"]

    subgraph sistema["Sistema comparador de precios"]
        UC1(["UC1 Recibir listas de precios"])
        UC2(["UC2 Validar y convertir precios"])
        UC3(["UC3 Detectar cambios mayores al 5 %"])
        UC4(["UC4 Actualizar lista de precios"])
        UC5(["UC5 Enviar reporte al dueño"])
        UC6(["UC6 Indicar proveedor más barato"])
    end

    prov --> UC1
    reloj --> UC1
    UC1 --> UC2
    UC2 --> UC3
    UC3 --> UC4
    UC4 --> UC6
    UC3 --> UC5
    UC6 --> UC5
    UC5 --> gmail
    gmail --> duenio
```

## Diagrama de clases

Son las mismas clases que están en [`flujo/comparar_precios.py`](flujo/comparar_precios.py).

```mermaid
classDiagram
    class Producto {
        +nombre: str
        +unidad_base: str
        +kg_por_pieza: float
        +convertir_a_base(precio, unidad) float
    }
    class PrecioProveedor {
        +proveedor: str
        +producto: str
        +precio_base: float
    }
    class Cambio {
        +proveedor: str
        +producto: str
        +anterior: float
        +nuevo: float
        +unidad_base: str
        +porcentaje: Decimal
        +es_alerta(umbral) bool
    }
    class ListaMaestra {
        +ruta: Path
        +precios: dict
        +comparar(precio, catalogo) Cambio
        +es_nuevo(precio) bool
        +actualizar(precio, catalogo, fecha)
        +guardar()
        +mejor_proveedor(vigentes) dict
        +sin_precio_vigente(vigentes) dict
    }
    class Reporte {
        +fecha: str
        +alertas: list
        +cambios_menores: list
        +nuevos: int
        +errores: list
        +mejores: dict
        +historicos: dict
        +texto_porcentaje(porcentaje) str
        +asunto() str
        +armar_texto() str
        +enviar()
    }

    Producto "1" <.. "*" PrecioProveedor : se convierte con
    ListaMaestra "1" o-- "*" PrecioProveedor : guarda
    ListaMaestra ..> Cambio : crea
    Reporte "1" o-- "*" Cambio : incluye
```

## Tabla de trazabilidad

Los pasos son los del diagrama de [6-flujo.md](6-flujo.md).

| Requisito | Caso de uso | Clase | Paso del flujo |
|---|---|---|---|
| RF1 | UC1 Recibir listas de precios | PrecioProveedor | 0. Disparador · 1. Leer las 3 listas |
| RF2 | UC2 Validar y convertir precios | Producto | 3. Convertir a unidad base |
| RF3 | UC3 Detectar cambios mayores al 5 % | Cambio, ListaMaestra | 4. Comparar · 5. ¿Mayor al 5 %? |
| RF4 | UC2 Validar y convertir precios | PrecioProveedor, Reporte | 2. Validar cada fila |
| RF5 | UC4 Actualizar lista de precios | ListaMaestra | 8. Guardar lista con commit |
| RF6 | UC5 Enviar reporte al dueño | Reporte | 7. Enviar correo |
| RF7 | UC6 Indicar proveedor más barato | ListaMaestra, Reporte | 6. Proveedor más barato |
| RNF1 | UC1 Recibir listas de precios | — (lo cumple `precios.yml`) | 0. Disparador |
| RNF2 | UC5 Enviar reporte al dueño | Reporte (lee los secretos) | 7. Enviar correo |
| RNF3 | UC1 a UC6 | Todas | 0 a 8 |

Comprobación: ningún requisito sin caso de uso, y ninguna clase sin requisito (Producto→RF2, PrecioProveedor→RF1/RF4, Cambio→RF3, ListaMaestra→RF3/RF5/RF7, Reporte→RF4/RF6/RF7).
