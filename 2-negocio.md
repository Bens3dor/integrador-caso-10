# Misión 2 · El negocio

**Cliente (ficticio):** Distribuidora de abarrotes El JB, Matehuala, S.L.P.
Compra abarrotes a 3 proveedores y los revende a tiendas de barrio y al público.

## Lienzo del modelo de negocio

| Bloque | Distribuidora El JB |
|---|---|
| **1. Segmentos de clientes** | Tiendas de abarrotes de la colonia que compran por mayoreo; público en general que compra al menudeo |
| **2. Propuesta de valor** | Precios competitivos y surtido completo de básicos (arroz, frijol, azúcar, huevo, lácteos, refrescos, pan) en un solo lugar |
| **3. Canales** | Mostrador del local, pedidos por WhatsApp y reparto a tiendas cercanas |
| **4. Relación con clientes** | Trato personal, crédito corto a tiendas frecuentes, aviso de ofertas |
| **5. Fuentes de ingreso** | Margen de ganancia sobre cada producto vendido (mayoreo y menudeo) |
| **6. Recursos clave** | Local y bodega, camioneta de reparto, lista de precios actualizada, relación con proveedores |
| **7. Actividades clave** | Comprar al mejor precio, mantener la lista de precios al día, surtir pedidos, repartir |
| **8. Socios clave** | 3 proveedores: A (vende por kilo), B (vende por pieza) y C (mezcla de ambos) |
| **9. Estructura de costos** | Compra de mercancía (el mayor costo), renta, sueldos, gasolina, luz |

## Proceso actual (a mano) y problema

Cada mañana el dueño recibe las 3 listas de precios, las revisa producto por producto, convierte con calculadora los precios por pieza a precio por kilo para poder compararlos, los compara contra los de ayer y actualiza su libreta/hoja de precios.

**Problemas:**
- Es lento y se hace todos los días.
- Al convertir pieza → kilo se cometen errores de cálculo.
- Si un proveedor sube un precio y no se nota, la distribuidora vende con menos ganancia.
- No es fácil ver cuál proveedor es el más barato hoy.

## Beneficio de la automatización

El dueño recibe cada mañana un correo con los cambios importantes (más del 5 %), los errores de las listas y el proveedor más barato por producto, sin hacer ninguna cuenta. La lista de precios se actualiza sola.

## Ahorro estimado

Fórmula del profesor: **tiempo que tarda hoy una operación × operaciones por semana**.

| Dato | Valor | Fuente |
|---|---|---|
| Tiempo medido a mano para 5 registros | 15 min 28 s = 928 s | Cronómetro, Misión 7 |
| Tiempo por registro | 928 ÷ 5 = 185.6 s | Cálculo |
| **Tiempo de una operación** (los 22 precios del día) | 185.6 × 22 = 4,083 s ≈ **68 min** | Cálculo |
| Operaciones por semana | 6 (lunes a sábado) | Supuesto del negocio |
| Tiempo a mano por semana | 68 × 6 = **408 min ≈ 6.8 h** | Fórmula del profesor |
| Tiempo automatizado por semana | 9 s × 6 = 54 s | Duración medida en *Actions* |
| **Ahorro por semana** | **≈ 6.8 horas** de trabajo del dueño | |

Además del tiempo, a mano se equivocó en 2 de 5 decisiones (40 %), justo en los productos por pieza. Un error así hace que la distribuidora no note una subida de precio y venda con menos ganancia.

> Supuesto: el tiempo por registro se mantiene igual para los 22 precios del día.
