Link tablero: https://tablero-inteligencia-de-negocio-nova.streamlit.app/inventarios
# NOVA RETAIL 2025: análisis de datos y plan de acción

Análisis del archivo `NOVA_RETAIL_Data_Kit_copia.xlsx` (enero a diciembre de 2025): problema, hallazgos, propuesta, uso de los datos, resultados esperados, KPI con metas, plan de 30 días y riesgos.

> **Notas importantes**
> - Los datos son **sintéticos**, creados para formación.
> - Cifras en pesos colombianos (COP). `M` = millones.
> - El **margen** se calcula como venta neta menos (unidades × costo unitario del producto). **No es utilidad**: no incluye gastos operativos ni logística.
> - Las **metas 2026 son propuestas** basadas en la línea base 2025 y deben validarse con las áreas comercial, operaciones y finanzas.

## Contenido

1. [Entregables](#1-entregables)
2. [Datos analizados](#2-datos-analizados)
3. [¿Qué problema queremos resolver?](#3-qué-problema-queremos-resolver)
4. [¿Qué encontramos en los datos?](#4-qué-encontramos-en-los-datos)
5. [¿Qué proponemos implementar?](#5-qué-proponemos-implementar)
6. [¿Cómo utilizaremos los datos?](#6-cómo-utilizaremos-los-datos)
7. [¿Qué resultado esperamos?](#7-qué-resultado-esperamos)
8. [¿Cómo mediremos el éxito? KPI y metas](#8-cómo-mediremos-el-éxito-kpi-y-metas)
9. [Días sin stock](#9-días-sin-stock)
10. [Metas por tienda: actual y propuesta](#10-metas-por-tienda-actual-y-propuesta)
11. [Primeros 30 días](#11-primeros-30-días)
12. [¿Qué podría dificultar la implementación?](#12-qué-podría-dificultar-la-implementación)
13. [Limitaciones del análisis](#13-limitaciones-del-análisis)

## 1. Entregables

| Entregable | Descripción | Enlace |
|---|---|---|
| Documento de análisis | Respuesta a las 8 preguntas, KPI y metas (editable) | https://claude.ai/artifact/JHVdXrLNE1esKomc7MgPnS |
| Dashboard de KPI | Gráficos mensuales, KPI con metas y metas por tienda | https://claude.ai/artifact/7MfoG1JA56tqvTvE2QNgwu |
| Presentación | 8 diapositivas, una por pregunta, editable, en verdes oscuros, negro y blanco | https://claude.ai/artifact/PRqhNEpRUrhdCECoQLcncG |
| README | Este archivo con toda la información | `README.md` |

## 2. Datos analizados

| Hoja | Contenido | Registros |
|---|---|---|
| `ventas` | Líneas de venta (fecha, producto, cliente, sede, canal, unidades, precio, descuento, venta bruta, descuento y neta) | 23.470 líneas, 22.520 transacciones |
| `productos` | Categoría, marca, proveedor, costo, precio de lista, rotación esperada, activo | 80 |
| `tiendas` | 12 tiendas físicas y el centro de distribución CD01 (ciudad, zona, área, índice de demanda, meta mensual) | 13 |
| `clientes` | Ciudad, registro, segmento, rango de edad, canal preferido, género declarado | 1.200 |
| `inventarios` | Inventario mensual por sede y producto (iniciales, vendidas, reabastecidas, finales, días sin stock) | 12.480 |
| `pedidos_online` | Estado, entrega, devolución y motivo de cada pedido online | 1.377 |
| `diccionario_datos` y `LEEME` | Descripción de campos y del kit | n/a |

**Calidad de los datos:** muy buena. Los cálculos de venta bruta, descuento y neta cuadran; no hay llaves huérfanas; el inventario concilia con las ventas (iniciales + reabastecidas − vendidas = finales) y las ventas de CD01 coinciden uno a uno con `pedidos_online`. Varias hojas traen filas vacías hasta la fila 1000 que se descartaron.

**Cobertura:** 1 de enero a 31 de diciembre de 2025; 6 ciudades (Bogotá, Medellín, Cali, Barranquilla, Bucaramanga y Pereira).

## 3. ¿Qué problema queremos resolver?

Crecer **con rentabilidad y con el capital bien utilizado**. Hoy se pierde valor en cuatro frentes:

1. **Descuentos sin retorno:** bajan el margen sin subir las unidades vendidas.
2. **Inventario inflado:** se duplicó en unidades durante el año.
3. **Metas que no guían:** ninguna tienda cumplió su meta mensual en ningún mes.
4. **Canal online frágil en el pico:** la entrega se alarga justo en noviembre y diciembre.

## 4. ¿Qué encontramos en los datos?

### Resultados generales

| Indicador | Valor |
|---|---|
| Venta bruta | $9.317 M |
| Descuentos | $181 M (1,9 % de la venta bruta) |
| **Venta neta** | **$9.136 M** |
| Unidades vendidas | 85.063 |
| Ticket medio | ≈ $406 mil |
| **Margen bruto** | **$3.407 M (37,3 %)** |
| Venta tiendas físicas | $8.819 M (96,5 %) |
| Venta online (CD01) | $317 M (3,5 %) |

### Estacionalidad

Venta neta mensual (M): ene 677 · feb 657 · mar 701 · abr 709 · may 727 · jun 708 · jul 767 · ago 744 · sep 744 · oct 801 · **nov 901 · dic 1.001**.

- Noviembre y diciembre vendieron un **31 % más** que el promedio de enero a octubre.
- Diciembre fue un **48 % mayor** que enero. El segundo semestre superó al primero en 18,6 %.

### Descuentos

| Descuento | Líneas | Unidades por línea | Margen |
|---|---|---|---|
| 0 % | 19.449 | 3,63 | 38,5 % |
| 5 % | 1.182 | 3,57 | 35,8 % |
| 10 % | 1.194 | 3,58 | 31,4 % |
| 15 % | 1.023 | 3,68 | 28,1 % |
| 20 % | 622 | 3,63 | 22,5 % |

- **Las líneas con descuento no venden más unidades** que las que no lo tienen (≈ 3,6).
- **Junio:** descuento efectivo de 2,95 % (habitual 1,4 %), pero la venta fue de $708 M, por debajo de mayo ($727 M).
- **Noviembre y diciembre:** el descuento subió a 3,3 % cuando la demanda ya era alta.

### Tiendas y metas

- Ninguna tienda cumplió su meta mensual en ningún mes.
- La suma de metas es de **$1.641 M al mes** frente a una venta real de tiendas de **$735 M al mes** (45 %).
- Cumplimiento anual: de 37 % (T01) a 55 % (T12). Ver la [tabla por tienda](#10-metas-por-tienda-actual-y-propuesta).
- Las tiendas pequeñas rinden más por m² (T12 $2,40 M/m² frente a T01 $1,98 M/m²).
- Bogotá concentra el 37 % de las ventas; Pereira, con 2 tiendas, supera a Barranquilla y Bucaramanga.
- El margen es casi idéntico en todas las tiendas (37,0 % a 37,6 %).

### Productos, categorías y proveedores

| Categoría | Venta neta | Participación | Margen |
|---|---|---|---|
| Pequeños electrodomésticos | $2.943 M | 32,2 % | 36,6 % |
| Tecnología cotidiana | $2.441 M | 26,7 % | 37,2 % |
| Bienestar | $1.635 M | 17,9 % | 37,3 % |
| Organización | $1.072 M | 11,7 % | 36,7 % |
| Decoración | $1.045 M | 11,4 % | **40,2 %** |

- **Concentración:** 46 de los 80 productos generan el 80 % de la venta. La Sanduchera 1 (P004) lidera con $369 M y $167 M de margen.
- **Productos inactivos:** 4 productos marcados como inactivos (P009, P039, P064, P067) vendieron **$484 M (5,3 %)**.
- **Proveedores:** B, C y E rinden 34,5 % a 35,6 % de margen; A, D y G, 39 % a 39,7 %.

### Inventario

- El **servicio es bueno**: solo 0,4 % de los registros tiene quiebre.
- Las unidades en inventario pasaron de ~40 mil (enero) a ~80 mil (diciembre).
- Valor a costo al cierre: **$5.337 M**, equivalente al **58 %** de la venta anual.
- Unos **$4.213 M** están en CD01 con cobertura mayor a 6 meses. Si CD01 abastece a las tiendas es esperable; si no, es capital inmovilizado. **Hay que confirmarlo.**
- Cobertura mediana por producto-sede: 2,5 meses (1.040 combinaciones; 80 superan los 6 meses, todas en CD01).

### Canal online

| Indicador | Valor |
|---|---|
| Pedidos | 1.377 ($317 M) |
| Entregados / devueltos / cancelados | 1.307 / 42 / 28 |
| Cancelación | 2,0 % |
| Devolución | 3,0 % |
| Cancelaciones + devoluciones | $16,2 M (5,1 %), que aparecen como venta neta |
| Entrega promedio | 3,6 días (3,3 el resto del año; ~4,5 en nov y dic) |
| Motivos de devolución | Entrega tardía (12), cambio de opinión (12), producto no esperado (11), producto defectuoso (7) |

- Barranquilla, Bucaramanga, Cali y Pereira tardan ~4 días; Bogotá y Medellín ~3,3.
- Pedidos mensuales: de 80 en enero a 222 en diciembre.

### Clientes

- **Segmentación poco útil:** Ocasional (676), Frecuente (412) y Premium (112) tienen el mismo ticket (~$405 mil) y la misma frecuencia (~19 compras al año).
- **Baja concentración:** el 10 % de los clientes aporta el 19 % de las ventas.
- **Canal preferido sin efecto:** quienes dicen preferir online compran 96,6 % en tienda.
- Edad con más venta: 26 a 35 años (31 %). Género: 50 % femenino, 45 % masculino, 5 % no especificado.

## 5. ¿Qué proponemos implementar?

1. **Política de descuentos con tope.** Máximo 10 % por defecto; 15 % o 20 % solo con aprobación y medición del efecto. Evitar promociones en picos de demanda natural.
2. **Metas de tienda recalibradas.** Meta mensual = venta 2025 ÷ 12 × 1,08, con índice estacional (noviembre y diciembre ≈ +30 %).
3. **Plan de inventario.** Cobertura objetivo por categoría, revisión del abastecimiento de CD01 y liquidación ordenada de productos inactivos.
4. **Plan de pico online (octubre a diciembre).** Refuerzo logístico en Barranquilla, Bucaramanga, Cali y Pereira, y alertas cuando la entrega supere 4 días.
5. **Gestión de catálogo y proveedores.** Cerrar el maestro de productos inactivos y renegociar costos con B, C y E.
6. **Segmentación por comportamiento.** Recencia, frecuencia y valor en lugar del segmento actual.

## 6. ¿Cómo utilizaremos los datos?

| Dato | Uso | Frecuencia |
|---|---|---|
| Ventas y descuentos | Medir unidades y margen de cada promoción antes de repetirla | Mensual |
| Inventarios | Alertas de cobertura (más de 4 o menos de 1,5 meses) y días sin stock | Mensual |
| Metas por tienda | Seguimiento contra la meta recalibrada | Mensual |
| Pedidos online | Entrega, cancelación y devolución por ciudad | Semanal en el pico |
| Clientes | Segmentos por recencia, frecuencia y valor | Trimestral |

## 7. ¿Qué resultado esperamos?

Escenarios estimados, con **volumen constante** (supuesto, no garantía):

- **≈ $45 M de margen adicional.** Bajar a 10 % los descuentos de 15 % y 20 % (≈ $656 M de venta bruta de esas líneas).
- **≈ $800 M de caja liberada** con 15 % menos de valor de inventario (sobre $5.337 M).
- **Online:** bajar cancelaciones más devoluciones de 5,1 % a ~3,5 %, y mantener la entrega por debajo de 4 días en el pico.
- **Gestión:** metas alcanzables que permitan distinguir a las tiendas líderes de las rezagadas.

## 8. ¿Cómo mediremos el éxito? KPI y metas

| KPI | Hoy (2025) | Meta propuesta | Frecuencia |
|---|---|---|---|
| Venta neta | $9.136 M | +8 % a +10 % | Mensual |
| Margen bruto | 37,3 % | 38,5 % a 39 % | Mensual |
| Descuento sobre venta bruta | 1,9 % | ≤ 1,5 % (picos ≤ 2,0 %) | Mensual |
| Líneas con descuento ≥ 15 % | 8,8 % | ≤ 4 % | Mensual |
| **Días sin stock** (por producto-sede-mes) | 0,008 | ≤ 0,01 (máx. 0,02 en un mes) | Mensual |
| **% de registros con quiebre** | 0,4 % (dic: 1,06 %) | ≤ 0,5 % todo el año | Mensual |
| Valor de inventario / venta anual | 58 % | ≤ 50 % | Mensual |
| Cobertura de inventario (meses) | mediana 2,5 | 2 a 3,5 por categoría | Mensual |
| Cumplimiento de meta por tienda | 37 % a 55 % | 90 % a 110 % (meta recalibrada) | Mensual |
| Días de entrega online (pico) | 4,5 | ≤ 3,8 (anual ≤ 3,5) | Semanal |
| Cancelación + devolución online | 5,1 % | ≤ 3,5 % | Mensual |
| Venta de productos inactivos | 5,3 % | ≤ 1 % | Mensual |
| Margen de proveedores B, C y E | ~35 % | ≥ 37 % | Trimestral |

## 9. Días sin stock

- Promedio: **0,008 días** por registro producto-sede-mes (≈ 100 días-producto-sede en todo el año).
- Registros con quiebre: **0,4 %** (47 de 12.480); todos tenían unidades al cierre del mes.
- Sube en el pico: 0,96 % en noviembre y **1,06 % en diciembre**.
- Por tienda: T10 (0,94 %) y T11 (0,83 %) son las más expuestas.
- Por categoría: Pequeños electrodomésticos (0,80 %) y Decoración (0,68 %) tienen más quiebres; Tecnología cotidiana, ninguno.

| Mes | % de registros con quiebre |
|---|---|
| Ene | 0,19 | 
| Feb | 0,48 |
| Mar | 0,19 |
| Abr | 0,19 |
| May | 0,38 |
| Jun | 0,38 |
| Jul | 0,38 |
| Ago | 0,10 |
| Sep | 0,00 |
| Oct | 0,19 |
| Nov | 0,96 |
| Dic | 1,06 |

**Meta propuesta:** mantener el servicio actual (≤ 0,01 días por registro y ≤ 0,5 % de registros con quiebre), **incluido el pico**, mientras se reduce el inventario. Es la restricción que protege el plan de inventario: bajar existencias sin generar quiebres.

## 10. Metas por tienda: actual y propuesta

| Sede | Ciudad | Venta 2025 | Meta mensual actual | Cumplimiento | Meta mensual propuesta |
|---|---|---|---|---|---|
| T01 | Bogotá | $830,5 M | $185 M | 37,4 % | $74,7 M |
| T02 | Bogotá | $795,3 M | $165 M | 40,2 % | $71,6 M |
| T03 | Bogotá | $702,7 M | $125 M | 46,9 % | $63,2 M |
| T04 | Bogotá | $772,5 M | $145 M | 44,4 % | $69,5 M |
| T05 | Medellín | $809,9 M | $170 M | 39,7 % | $72,9 M |
| T06 | Medellín | $735,3 M | $138 M | 44,4 % | $66,2 M |
| T07 | Cali | $775,1 M | $150 M | 43,1 % | $69,8 M |
| T08 | Cali | $682,3 M | $120 M | 47,4 % | $61,4 M |
| T09 | Barranquilla | $730,2 M | $128 M | 47,5 % | $65,7 M |
| T10 | Bucaramanga | $679,3 M | $112 M | 50,6 % | $61,1 M |
| T11 | Pereira | $658,1 M | $105 M | 52,2 % | $59,2 M |
| T12 | Pereira | $648,0 M | $98 M | 55,1 % | $58,3 M |

Meta propuesta = venta 2025 ÷ 12 × 1,08. En el seguimiento se ajusta por estacionalidad (noviembre y diciembre ≈ +30 %). El +8 % de crecimiento es un supuesto a validar.

## 11. Primeros 30 días

| Semana | Foco | Acciones |
|---|---|---|
| 1 | **Alinear** | Validar con finanzas la definición de margen y con operaciones el rol de CD01. Confirmar por qué siguen vendiendo los 4 productos inactivos. |
| 2 | **Diagnosticar** | Medir el efecto real de cada promoción 2025 por producto. Listar productos con cobertura mayor a 6 meses y definir si se liquidan, trasladan o detienen. |
| 3 | **Decidir** | Aprobar la política de descuentos, las metas recalibradas por tienda y las metas de KPI. |
| 4 | **Activar** | Publicar el tablero con actualización mensual, activar alertas de cobertura y entrega online, y preparar el plan logístico del pico. Primera revisión con dirección. |

## 12. ¿Qué podría dificultar la implementación?

| Riesgo | Mitigación |
|---|---|
| Resistencia comercial a recortar descuentos por temor a perder ventas | Pilotos en pocas tiendas y categorías, con medición |
| Metas más bajas percibidas como retroceso | Explicarlas como alcanzables y ligar incentivos a ellas |
| Calidad y alcance de los datos (sintéticos, margen sin gastos operativos, rol de CD01 sin confirmar) | Validar definiciones con finanzas y operaciones en la semana 1 |
| Falta de atribución: no se sabe qué campaña originó cada descuento | Registrar la promoción asociada a cada descuento |
| Capacidad logística en ciudades intermedias y en el pico | Plan de refuerzo de octubre a diciembre y alertas de entrega |
| Disciplina de proveedores: renegociar depende de volumen y alternativas | Priorizar B, C y E y evaluar proveedores sustitutos |

## 13. Limitaciones del análisis

- **Margen bruto sobre costo unitario**, no utilidad.
- Una venta online **cancelada o devuelta aparece incluida** en la venta neta de CD01.
- Los escenarios de impacto asumen **volumen constante** y deben validarse financieramente.
- Los datos son **sintéticos**: los patrones son más uniformes que en datos reales.
- El archivo no permite confirmar el rol de CD01 ni por qué los productos inactivos siguen vendiendo.
- Las metas de KPI son propuestas basadas en 2025, no compromisos.
