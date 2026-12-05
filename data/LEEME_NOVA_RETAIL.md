# NOVA RETAIL — Data Kit para Digital Transformation Lab

## Contexto
NOVA RETAIL es una empresa ficticia colombiana con 12 tiendas físicas en Bogotá, Medellín, Cali, Barranquilla, Bucaramanga y Pereira, además de un canal de comercio electrónico. El conjunto de datos simula la operación de enero a diciembre de 2025.

## Archivos incluidos
- `ventas.csv`: detalle de líneas de venta de los canales físico y online.
- `productos.csv`: catálogo, categoría, marca, proveedor, costo y precio de lista.
- `tiendas.csv`: 12 tiendas físicas y un centro de distribución para pedidos online (CD01).
- `clientes.csv`: 1.200 perfiles de clientes anonimizados y sintéticos.
- `inventarios.csv`: corte mensual de inventario por sede y producto.
- `pedidos_online.csv`: información de pedidos, entregas y devoluciones del canal online.
- `diccionario_datos.csv`: definición de campos, tipos y relaciones.

## Relaciones principales
- `ventas.id_producto` → `productos.id_producto`
- `ventas.id_cliente` → `clientes.id_cliente`
- `ventas.id_sede` → `tiendas.id_sede`
- `inventarios.id_producto` → `productos.id_producto`
- `inventarios.id_sede` → `tiendas.id_sede`
- `ventas.id_transaccion` → `pedidos_online.id_pedido` (solo para ventas online)
- `pedidos_online.id_cliente` → `clientes.id_cliente`

## Consideraciones para el análisis
- Todos los datos son ficticios y se crearon para fines educativos. No representan empresas ni personas reales.
- Los valores monetarios están expresados en pesos colombianos (COP).
- `venta_neta_cop` representa ingresos después de descuentos, no utilidad. Para estimar margen bruto, se puede restar el costo de los productos (`unidades × costo_unitario_cop`).
- `pedidos_online` contiene pedidos entregados, cancelados y devueltos. Para medir ventas online realizadas, revisa `estado_pedido`; el valor del pedido representa el valor solicitado después de descuentos, no necesariamente ingreso reconocido.
- El centro de distribución `CD01` representa la operación logística del canal online; no es una tienda física.
- `inventarios` contiene un registro por mes, sede y producto. `unidades_vendidas_mes` está conciliada con la tabla `ventas`.
- El balance mensual de inventario es coherente: unidades iniciales + unidades reabastecidas - unidades vendidas = unidades finales.
- En `pedidos_online`, los pedidos cancelados no tienen fecha ni días de entrega. Los pedidos devueltos sí tienen información de entrega.
- Las fechas de registro de clientes son anteriores al periodo de ventas analizado.

## Preguntas sugeridas para explorar
1. ¿Qué ciudades, tiendas y canales generan más ventas netas?
2. ¿Qué categorías o productos aportan más al margen bruto estimado?
3. ¿Cómo cambia la participación del canal online a lo largo del año?
4. ¿Qué productos presentan señales de baja rotación o exceso de inventario?
5. ¿Qué relación se observa entre días sin stock y unidades vendidas?
6. ¿En qué ciudades o meses se presentan mayores tiempos de entrega?
7. ¿Qué segmentos de clientes compran más y por qué canal?
8. ¿Qué oportunidades de integración omnicanal podrían mejorar la experiencia del cliente?

## Recomendación didáctica
No es necesario responder todas las preguntas. Cada equipo debería identificar tres hallazgos respaldados por datos, seleccionar dos o tres oportunidades de transformación y priorizar una iniciativa principal.
