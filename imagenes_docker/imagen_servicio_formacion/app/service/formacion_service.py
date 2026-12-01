import httpx as http
import polars as pl
from typing import List
from fastapi import HTTPException

from model.estudiantes_model import Alumno, Estudiante, InfoCurso

class FormacionService:
    url = "http://10.95.146.202:8001"
    url1 = url+"/alumno"
    url2 = url+"/alumnos"

    def alta_estudiante(self, estudiante: Estudiante):
        alumno:Alumno = Alumno(estudiante.nombre,estudiante.curso,estudiante.email,estudiante.calificacion)
        resp = http.post(self.url1, json=vars(alumno))
        if resp.status_code >= 400:
            raise HTTPException(
                status_code = resp.status_code,
                detail = resp.text
            )
        return resp.json()

    def buscar_por_rango(self, nota_min: float, nota_max: float):
        resp = http.get(self.url2)
        alumnos = resp.json()
        alumnos_rango = [a for a in alumnos if float(nota_min) <= a['nota'] <= float(nota_max)]
        return list(map(lambda a: Estudiante(nombre=a['nombre'],curso=a["curso"],email=a["email"],calificacion=a["nota"]), alumnos_rango))

    def obtener_datos(self):
        resp = http.get(self.url2)
        alumnos = resp.json()
        dt = pl.DataFrame(alumnos)
        #agrupa por curso y para cada grupo añade una columna
        #con la nota media de cada curso
        df_group = dt.group_by("curso").agg(pl.col("nota").mean().alias("media"))
        df_group = df_group.to_dicts()
        #transforma en una lista de objetos Info_Curso
        return list(map(lambda a:InfoCurso(**a),df_group))