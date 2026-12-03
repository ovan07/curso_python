from config.app_config import connection_pool

SQL_LINEAS = """
    select v.id as venta_id, v.fecha,
           c.id as cliente_id, c.nombre as cliente,
           p.id as producto_id, p.nombre as producto, p.categoria, p.tipo,
           d.cantidad, d.precio_unitario, p.coste
    from ventas v
    join detalle_ventas d on d.venta_id = v.id
    join clientes c on c.id = v.cliente_id
    join productos p on p.id = d.producto_id
    where (%s is null or v.fecha >= %s)
      and (%s is null or v.fecha < date_add(%s, interval 1 day))
      and (%s is null or p.categoria = %s)
    order by v.fecha, v.id, d.id
"""


class EstadisticasRepository:
    def find_lineas(self, desde=None, hasta=None, categoria=None):
        # Una fila por línea de venta, con cliente y producto ya unidos
        con = connection_pool.get_connection()
        try:
            cursor = con.cursor(dictionary=True)
            cursor.execute(SQL_LINEAS, (desde, desde, hasta, hasta, categoria, categoria))
            return cursor.fetchall()
        finally:
            con.close()
