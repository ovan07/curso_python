from datetime import datetime
from model.ventas_model import Venta
from config.app_config import connection_pool

SQL_VENTAS = """
    select v.id, v.cliente_id, v.fecha,
           d.producto_id, d.cantidad, d.precio_unitario
    from ventas v
    join detalle_ventas d on d.venta_id = v.id
    where (%s is null or v.fecha >= %s)
      and (%s is null or v.fecha < date_add(%s, interval 1 day))
      and (%s is null or v.id = %s)
    order by v.fecha desc, v.id, d.id
"""


def _agrupar(filas):
    #Une las filas venta+detalle en una lista de ventas, cada una con sus líneas
    ventas = {}
    for f in filas:
        venta = ventas.setdefault(f["id"], {
            "id": f["id"], "cliente_id": f["cliente_id"], "fecha": f["fecha"], "lineas": []
        })
        venta["lineas"].append({
            "producto_id": f["producto_id"],
            "cantidad": f["cantidad"],
            "precio_unitario": f["precio_unitario"],
        })
    return list(ventas.values())


class VentasRepository:
    def save(self, venta: Venta):
        #Guarda venta + detalle y descuenta stock en una única transacción.
        con = connection_pool.get_connection()
        try:
            cursor = con.cursor()
            cursor.execute("insert into ventas (cliente_id, fecha) values (%s, %s)",
                           (venta.cliente_id, venta.fecha or datetime.now()))
            venta_id = cursor.lastrowid
            cursor.executemany(
                "insert into detalle_ventas (venta_id, producto_id, cantidad, precio_unitario) "
                "values (%s, %s, %s, %s)",
                [(venta_id, vl.producto_id, vl.cantidad, vl.precio_unitario) for vl in venta.lineas])
            cursor.executemany(
                "update productos set stock = stock - %s where id=%s and stock is not null",
                [(vl.cantidad, vl.producto_id) for vl in venta.lineas])
            con.commit()
            return venta_id
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def find_all(self, desde=None, hasta=None):
        con = connection_pool.get_connection()
        try:
            cursor = con.cursor(dictionary=True)
            cursor.execute(SQL_VENTAS, (desde, desde, hasta, hasta, None, None))
            return _agrupar(cursor.fetchall())
        finally:
            con.close()

    def find_by_id(self, id: int):
        con = connection_pool.get_connection()
        try:
            cursor = con.cursor(dictionary=True)
            cursor.execute(SQL_VENTAS, (None, None, None, None, id, id))
            ventas = _agrupar(cursor.fetchall())
            if ventas:
                return ventas[0]
            else:
                return None
        finally:
            con.close()
