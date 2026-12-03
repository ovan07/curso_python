from model.producto_model import Producto, ProductoFisico, ProductoDigital
from config.app_config import connection_pool


class ProductosRepository:
    def save_fisico(self, producto: ProductoFisico):
        sql = ("insert into productos (nombre, categoria, tipo, precio, coste, stock, peso_kg) "
               "values (%s,%s,%s,%s,%s,%s,%s)")
        valores = (producto.nombre,producto.categoria,producto.tipo,producto.precio,producto.coste,producto.stock,producto.peso_kg)
        return self.save(sql, valores)

    def save_digital(self, producto: ProductoDigital):
        sql = ("insert into productos (nombre, categoria, tipo, precio, coste, tamano_mb, licencia) "
               "values (%s,%s,%s,%s,%s,%s,%s)")
        valores = (producto.nombre,producto.categoria,producto.tipo,producto.precio,producto.coste,producto.tamano_mb,producto.licencia)
        return self.save(sql, valores)

    def save(self, sql: str, valores: tuple):
        con = connection_pool.get_connection()
        try:
            cursor = con.cursor()
            cursor.execute(sql, valores)
            con.commit()
            return cursor.lastrowid
        finally:
            con.close()

    def find_all(self):
        sql = "select * from productos"
        con = connection_pool.get_connection()
        try:
            cursor = con.cursor(dictionary=True)
            cursor.execute(sql)
            resultados = cursor.fetchall()
            # Diagnóstico en consola
            print("Columnas detectadas:", cursor.column_names)
            if resultados:
                print("Primera fila:", resultados[0])
            return resultados
        finally:
            con.close()

    def find_fisicos(self):
        sql = "select * from productos where tipo = 'fisico'"
        con = connection_pool.get_connection()
        try:
            cursor = con.cursor(dictionary=True)
            cursor.execute(sql)
            return cursor.fetchall()
        finally:
            con.close()

    def find_digitales(self):
        sql = "select * from productos where tipo = 'digital'"
        con = connection_pool.get_connection()
        try:
            cursor = con.cursor(dictionary=True)
            cursor.execute(sql)
            return cursor.fetchall()
        finally:
            con.close()

    def find_by_id(self, id: int):
        sql = "select * from productos where id=%s"
        con = connection_pool.get_connection()
        try:
            cursor = con.cursor(dictionary=True)
            cursor.execute(sql, (id,))
            return cursor.fetchone()
        finally:
            con.close()

    def find_by_nombre(self, nombre: str):
        sql = "select * from productos where nombre=%s"
        con = connection_pool.get_connection()
        try:
            cursor = con.cursor(dictionary=True)
            cursor.execute(sql, (nombre,))
            return cursor.fetchone()
        finally:
            con.close()