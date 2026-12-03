from mysql.connector import pooling
import os


dbconfig = {
    "user": "root",
    #"password": os.getenv("PASS_DB", "root"),
    #"host": os.getenv("HOST_DB", "localhost"),
    "password": "root",
    "host": "localhost",
    "port": 3306,
    "database": "tienda",
    "charset": "utf8mb4"
}

connection_pool = pooling.MySQLConnectionPool(
    pool_name="tienda_pool",
    pool_size=5,
    **dbconfig
)
