"""
Caso 10 - Distribuidora de abarrotes
Cada mañana compara las listas de precios de 3 proveedores, detecta cambios
mayores al 5 %, actualiza la lista maestra y avisa al dueño por correo.

Restricción del caso: un proveedor vende por kilo y otro por pieza.
Solución: antes de comparar, todo precio se convierte a la "unidad base"
del producto usando datos/catalogo.csv (cuántos kg pesa una pieza).

Solo usa la biblioteca estándar de Python (no hay que instalar nada).
"""

import csv
import math
import os
import smtplib
import sys
from datetime import datetime
from decimal import Decimal
from email.message import EmailMessage
from pathlib import Path
from zoneinfo import ZoneInfo

# ---------------------------------------------------------------------------
# Configuración (rutas y valores que vienen del flujo, no escritos a mano)
# ---------------------------------------------------------------------------
RAIZ = Path(__file__).resolve().parent.parent      # carpeta del repositorio
CARPETA_ENTRADA = RAIZ / "entrada"                 # listas de los proveedores
ARCHIVO_CATALOGO = RAIZ / "datos" / "catalogo.csv"
ARCHIVO_LISTA = RAIZ / "datos" / "lista_precios.csv"
PROVEEDORES = ["proveedor_a", "proveedor_b", "proveedor_c"]
UMBRAL = Decimal(os.environ.get("UMBRAL_PORCENTAJE", "5"))  # % de cambio (decimal exacto)
ZONA = ZoneInfo("America/Mexico_City")


# ---------------------------------------------------------------------------
# Clases del modelo (son las mismas del diagrama de clases de 4-planos.md)
# ---------------------------------------------------------------------------
class Producto:
    """Un producto del catálogo de la distribuidora."""

    def __init__(self, nombre, unidad_base, kg_por_pieza):
        self.nombre = nombre
        self.unidad_base = unidad_base          # "kg" o "pieza"
        self.kg_por_pieza = kg_por_pieza        # None si no aplica

    def convertir_a_base(self, precio, unidad):
        """Convierte un precio a la unidad base. Aquí se cumple la restricción.

        Ejemplo: queso a $46 la pieza, la pieza pesa 0.4 kg -> $115 por kg.
        Si la conversión no es posible, lanza ValueError con el motivo.
        """
        if unidad == self.unidad_base:
            return precio
        if self.kg_por_pieza is None:
            raise ValueError(
                f"'{self.nombre}' solo se maneja por {self.unidad_base}, "
                f"no se puede convertir desde {unidad}")
        if unidad == "pieza" and self.unidad_base == "kg":
            return precio / self.kg_por_pieza
        if unidad == "kg" and self.unidad_base == "pieza":
            return precio * self.kg_por_pieza
        raise ValueError(f"unidad desconocida '{unidad}'")


class PrecioProveedor:
    """Un renglón válido de la lista de un proveedor, ya convertido."""

    def __init__(self, proveedor, producto, precio_base):
        self.proveedor = proveedor
        self.producto = producto
        self.precio_base = precio_base


class Cambio:
    """Diferencia entre el precio anterior y el de hoy."""

    def __init__(self, proveedor, producto, anterior, nuevo, unidad_base):
        self.proveedor = proveedor
        self.producto = producto
        self.anterior = anterior
        self.nuevo = nuevo
        self.unidad_base = unidad_base
        # Se calcula con Decimal (aritmética decimal exacta) y SIN redondear.
        # Con float, 34.00 -> 35.70 daría 5.000000000000009 % y el frijol
        # saldría como alerta; con round(), 200.00 -> 210.01 (5.005 %) quedaría
        # en 5.00 % y NO saldría como alerta. El redondeo solo se hace al
        # mostrar el porcentaje en el correo (ver Reporte.armar_texto).
        dec_anterior = Decimal(str(anterior))
        dec_nuevo = Decimal(str(nuevo))
        self.porcentaje = (dec_nuevo - dec_anterior) / dec_anterior * 100

    def es_alerta(self, umbral):
        """True si el cambio es MAYOR al umbral (5 % exacto no es alerta)."""
        return abs(self.porcentaje) > Decimal(str(umbral))


# ---------------------------------------------------------------------------
# Paso 1: leer el catálogo
# ---------------------------------------------------------------------------
def leer_catalogo(ruta):
    catalogo = {}
    with open(ruta, newline="", encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            nombre = normalizar(fila["producto"])
            kg = fila["kg_por_pieza"].strip()
            catalogo[nombre] = Producto(nombre, fila["unidad_base"].strip(),
                                        float(kg) if kg else None)
    return catalogo


def normalizar(texto):
    """Quita espacios sobrantes y pasa a minúsculas: ' Arroz ' -> 'arroz'."""
    return " ".join((texto or "").split()).lower()


# ---------------------------------------------------------------------------
# Pasos 2 y 3: leer cada lista, validar cada fila y convertir unidades
# ---------------------------------------------------------------------------
def leer_proveedor(proveedor, catalogo, errores):
    """Devuelve los precios válidos. Las filas malas van a 'errores'
    y el proceso sigue con las demás (no se detiene por un error)."""
    ruta = CARPETA_ENTRADA / f"{proveedor}.csv"
    if not ruta.exists():
        errores.append(f"{proveedor}: no llegó su lista ({ruta.name})")
        return []

    validos = []
    with open(ruta, newline="", encoding="utf-8") as f:
        lector = csv.DictReader(f)
        if not lector.fieldnames or not {"producto", "precio", "unidad"} <= set(lector.fieldnames):
            errores.append(f"{proveedor}: el archivo no tiene las columnas producto, precio, unidad")
            return []
        for num, fila in enumerate(lector, start=2):   # fila 1 = encabezados
            try:
                validos.append(validar_fila(proveedor, fila, catalogo))
            except ValueError as e:
                errores.append(f"{proveedor}, fila {num}: {e}")
    return validos


def validar_fila(proveedor, fila, catalogo):
    nombre = normalizar(fila.get("producto"))
    if nombre not in catalogo:
        raise ValueError(f"producto '{nombre}' no está en el catálogo")
    texto_precio = (fila.get("precio") or "").strip()
    if not texto_precio:
        raise ValueError(f"'{nombre}' no trae precio")
    try:
        precio = float(texto_precio)
    except ValueError:
        raise ValueError(f"'{nombre}' trae un precio que no es número: '{texto_precio}'")
    # float() también acepta "nan", "inf" o "1e309" (infinito): no son precios.
    if not math.isfinite(precio):
        raise ValueError(f"'{nombre}' trae un precio que no es un número finito: '{texto_precio}'")
    if precio <= 0:
        raise ValueError(f"'{nombre}' trae un precio menor o igual a cero: {precio}")
    unidad = normalizar(fila.get("unidad"))
    if unidad not in ("kg", "pieza"):
        raise ValueError(f"'{nombre}' trae una unidad no válida: '{unidad}'")
    producto = catalogo[nombre]
    precio_base = round(producto.convertir_a_base(precio, unidad), 2)
    return PrecioProveedor(proveedor, nombre, precio_base)


# ---------------------------------------------------------------------------
# Lista maestra (la "lista" de la distribuidora que se actualiza cada día)
# ---------------------------------------------------------------------------
class ListaMaestra:
    COLUMNAS = ["proveedor", "producto", "precio_base", "unidad_base", "actualizado"]

    def __init__(self, ruta):
        self.ruta = ruta
        self.precios = {}          # (proveedor, producto) -> fila (dict)
        if ruta.exists():
            with open(ruta, newline="", encoding="utf-8") as f:
                for fila in csv.DictReader(f):
                    self.precios[(fila["proveedor"], fila["producto"])] = fila

    # Paso 4 y 5: comparar contra lo anterior
    def comparar(self, precio, catalogo):
        """Devuelve un Cambio, o None si el producto es nuevo o no cambió."""
        anterior = self.precios.get((precio.proveedor, precio.producto))
        if anterior is None:
            return None
        valor_anterior = float(anterior["precio_base"])
        if valor_anterior == precio.precio_base:
            return None
        return Cambio(precio.proveedor, precio.producto, valor_anterior,
                      precio.precio_base, catalogo[precio.producto].unidad_base)

    def es_nuevo(self, precio):
        return (precio.proveedor, precio.producto) not in self.precios

    # Paso 6: actualizar y guardar
    def actualizar(self, precio, catalogo, fecha):
        self.precios[(precio.proveedor, precio.producto)] = {
            "proveedor": precio.proveedor,
            "producto": precio.producto,
            "precio_base": f"{precio.precio_base:.2f}",
            "unidad_base": catalogo[precio.producto].unidad_base,
            "actualizado": fecha,
        }

    def guardar(self):
        with open(self.ruta, "w", newline="", encoding="utf-8") as f:
            escritor = csv.DictWriter(f, fieldnames=self.COLUMNAS)
            escritor.writeheader()
            for clave in sorted(self.precios):
                escritor.writerow(self.precios[clave])

    def mejor_proveedor(self, vigentes):
        """Cambio pedido por el cliente: el proveedor más barato por producto.

        Solo compara los precios VIGENTES: los que llegaron válidos en esta
        ejecución (vigentes = conjunto de claves (proveedor, producto)).
        Un precio guardado de otro día (porque hoy la fila traía error o el
        proveedor no lo mandó) ya no se recomienda como si fuera de hoy.
        """
        mejores = {}
        for clave in vigentes:
            fila = self.precios[clave]
            actual = mejores.get(fila["producto"])
            if actual is None or float(fila["precio_base"]) < float(actual["precio_base"]):
                mejores[fila["producto"]] = fila
        return mejores

    def sin_precio_vigente(self, vigentes):
        """Productos que hoy no tienen ningún precio vigente.

        Para cada uno devuelve su último precio guardado (el más reciente),
        que se muestra en el reporte marcado como HISTÓRICO, no como de hoy.
        """
        con_vigente = {producto for (_, producto) in vigentes}
        historicos = {}
        for clave, fila in self.precios.items():
            if clave in vigentes or fila["producto"] in con_vigente:
                continue
            actual = historicos.get(fila["producto"])
            if actual is None or fila["actualizado"] > actual["actualizado"]:
                historicos[fila["producto"]] = fila
        return historicos


# ---------------------------------------------------------------------------
# Paso 7: armar el reporte y enviarlo al dueño
# ---------------------------------------------------------------------------
class Reporte:
    def __init__(self, fecha):
        self.fecha = fecha
        self.alertas = []
        self.cambios_menores = []
        self.nuevos = 0
        self.errores = []
        self.mejores = {}
        self.historicos = {}       # productos sin precio vigente hoy

    @staticmethod
    def texto_porcentaje(porcentaje):
        """Redondea el porcentaje SOLO para mostrarlo en el correo.

        Normalmente con 2 decimales (+7.14). Si al redondear parecería
        exactamente el umbral sin serlo (5.005 % se vería como +5.00), se
        muestran 3 decimales (+5.005) para que el dueño entienda la alerta.
        """
        texto = f"{porcentaje:+.2f}"
        if abs(Decimal(texto)) == UMBRAL and abs(porcentaje) != UMBRAL:
            texto = f"{porcentaje:+.3f}"
        return texto

    def asunto(self):
        return (f"Precios de proveedores {self.fecha}: {len(self.alertas)} cambio(s) "
                f"mayor(es) al {UMBRAL:g} %, {len(self.errores)} error(es)")

    def armar_texto(self):
        lineas = [f"Reporte de precios de proveedores - {self.fecha}", ""]
        lineas.append(f"CAMBIOS MAYORES AL {UMBRAL:g} % ({len(self.alertas)}):")
        for c in self.alertas:
            flecha = "SUBIÓ" if c.porcentaje > 0 else "BAJÓ"
            lineas.append(f"  - {c.producto} ({c.proveedor}): {flecha} {self.texto_porcentaje(c.porcentaje)} % "
                          f"de ${c.anterior:.2f} a ${c.nuevo:.2f} por {c.unidad_base}")
        if not self.alertas:
            lineas.append("  (ninguno)")
        lineas += ["", f"Cambios menores o iguales al {UMBRAL:g} %: {len(self.cambios_menores)}"]
        for c in self.cambios_menores:
            lineas.append(f"  - {c.producto} ({c.proveedor}): {self.texto_porcentaje(c.porcentaje)} %")
        lineas += ["", f"Precios registrados por primera vez: {self.nuevos}", ""]
        lineas.append(f"ERRORES EN LAS LISTAS ({len(self.errores)}) - estas filas NO se aplicaron:")
        for e in self.errores:
            lineas.append(f"  - {e}")
        if not self.errores:
            lineas.append("  (ninguno)")
        lineas += ["", "PROVEEDOR MÁS BARATO HOY (solo precios válidos recibidos hoy, "
                       "por unidad base):"]
        for producto in sorted(self.mejores):
            fila = self.mejores[producto]
            lineas.append(f"  - {producto}: {fila['proveedor']} a ${fila['precio_base']} "
                          f"por {fila['unidad_base']}")
        if not self.mejores:
            lineas.append("  (ninguno: hoy no llegó ningún precio válido)")
        if self.historicos:
            lineas += ["", "SIN PRECIO VÁLIDO HOY (último precio conocido, HISTÓRICO, "
                           "no se recomienda):"]
            for producto in sorted(self.historicos):
                fila = self.historicos[producto]
                lineas.append(f"  - {producto}: {fila['proveedor']} a ${fila['precio_base']} "
                              f"por {fila['unidad_base']} (del {fila['actualizado']})")
        return "\n".join(lineas)

    def enviar(self):
        """Manda el correo con Gmail. Los datos de acceso vienen de GitHub Secrets."""
        # .strip() quita espacios o saltos de línea que se pegan sin querer al
        # guardar el secreto; a la clave también se le quitan los espacios internos.
        remitente = os.environ.get("CORREO_REMITENTE", "").strip()
        clave = os.environ.get("CORREO_CLAVE", "").replace(" ", "").strip()
        destino = os.environ.get("CORREO_DUENO", "").strip()
        if not (remitente and clave and destino):
            raise RuntimeError("Faltan los secretos CORREO_REMITENTE, CORREO_CLAVE o CORREO_DUENO")
        mensaje = EmailMessage()
        mensaje["Subject"] = self.asunto()
        mensaje["From"] = remitente
        mensaje["To"] = destino
        mensaje.set_content(self.armar_texto())
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as servidor:
            servidor.login(remitente, clave)
            servidor.send_message(mensaje)


# ---------------------------------------------------------------------------
# Programa principal: une todos los pasos del flujo
# ---------------------------------------------------------------------------
def main():
    fecha = datetime.now(ZONA).strftime("%Y-%m-%d %H:%M")
    catalogo = leer_catalogo(ARCHIVO_CATALOGO)
    lista = ListaMaestra(ARCHIVO_LISTA)
    reporte = Reporte(fecha)
    vigentes = set()       # (proveedor, producto) que llegaron válidos HOY

    for proveedor in PROVEEDORES:
        for precio in leer_proveedor(proveedor, catalogo, reporte.errores):
            vigentes.add((precio.proveedor, precio.producto))
            if lista.es_nuevo(precio):
                reporte.nuevos += 1
            else:
                cambio = lista.comparar(precio, catalogo)
                if cambio and cambio.es_alerta(UMBRAL):
                    reporte.alertas.append(cambio)
                elif cambio:
                    reporte.cambios_menores.append(cambio)
            lista.actualizar(precio, catalogo, fecha)

    reporte.mejores = lista.mejor_proveedor(vigentes)
    reporte.historicos = lista.sin_precio_vigente(vigentes)
    print(reporte.asunto())
    print(reporte.armar_texto())

    # Primero se avisa y DESPUÉS se guarda: si el correo falla, la lista no se
    # actualiza y mañana se vuelven a detectar los mismos cambios (no se pierden).
    if "--sin-correo" not in sys.argv:
        reporte.enviar()
        print("Correo enviado al dueño.")
    lista.guardar()
    print(f"Lista maestra actualizada: {ARCHIVO_LISTA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
