from model.cliente_model import Cliente
from config.app_config import connection_pool


class ClientesRepository:
    def save(self, cliente: Cliente):
        sql = "insert into clientes (nombre, email, ciudad, fecha_alta) values(%s, %s, %s, %s)"
        con = connection_pool.get_connection()
        try:
            cursor = con.cursor()
            cursor.execute(sql, (cliente.nombre, cliente.email, cliente.ciudad, cliente.fecha_alta))
            con.commit()
            return cliente
        finally:
            con.close()

    def find_all(self):
        sql = "select * from clientes"
        con = connection_pool.get_connection()
        try:
            cursor = con.cursor(dictionary=True)
            cursor.execute(sql)
            return cursor.fetchall()
        finally:
            con.close()

    def find_by_id(self, id: int):
        sql = "select * from clientes where id=%s"
        con = connection_pool.get_connection()
        try:
            cursor = con.cursor(dictionary=True)
            cursor.execute(sql, (id,))
            return cursor.fetchone()
        finally:
            con.close()

    def find_by_email(self, email: str):
        sql = "select * from clientes where email=%s"
        con = connection_pool.get_connection()
        try:
            cursor = con.cursor(dictionary=True)
            cursor.execute(sql, (email,))
            return cursor.fetchone()
        finally:
            con.close()