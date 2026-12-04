import os
import httpx as http
import polars as pl
from fastapi import HTTPException
from model.estudiantes_model import Alumno, Estudiante, InfoCurso


class FormacionService:
    url_base = "http://localhost:8000"
    url1 = url_base+"/alumno"
    url2 = url_base+"/alumnos"
    url_login = url_base+"/login"
    token: str
    USERNAME = "user1"
    PASSWORD = "user1"

    def __init__(self):
        self.token = self.obtener_token()

    # obtiene el token al principio llamando a la direccion del controlador
    def obtener_token(self):
        try:
            response = http.post(self.url_login, json={"username": self.USERNAME, "password": self.PASSWORD})
            response.raise_for_status()
            return response.json().get("access_token")
        except http.HTTPStatusError:
            raise Exception("Error al obtener el token de acceso")

    def alta_estudiante(self, estudiante: Estudiante):
        alumno:Alumno = Alumno(estudiante.nombre,estudiante.curso,estudiante.email,estudiante.calificacion)
        headers = {"Authorization": f"Bearer {self.token}"}
        resp = http.post(self.url1, json=vars(alumno), headers=headers)
        if resp.status_code >= 400:
            raise HTTPException(
                status_code = resp.status_code,
                detail = resp.text
            )
        return resp.json()

    def buscar_por_rango(self, nota_min: float, nota_max: float):
        headers = {"Authorization": f"Bearer {self.token}"}
        resp = http.get(self.url2, headers=headers)
        alumnos = resp.json()
        alumnos_rango = [a for a in alumnos if float(nota_min) <= a['nota'] <= float(nota_max)]
        return list(map(lambda a: Estudiante(nombre=a['nombre'],curso=a["curso"],email=a["email"],calificacion=a["nota"]), alumnos_rango))

    def obtener_datos(self):
        headers = {"Authorization": f"Bearer {self.token}"}
        resp = http.get(self.url2, headers=headers)
        alumnos = resp.json()
        dt = pl.DataFrame(alumnos)
        #agrupa por curso y para cada grupo añade una columna
        #con la nota media de cada curso
        df_group = dt.group_by("curso").agg(pl.col("nota").mean().alias("media"))
        df_group = df_group.to_dicts()
        #transforma en una lista de objetos Info_Curso
        return list(map(lambda a:InfoCurso(**a),df_group))