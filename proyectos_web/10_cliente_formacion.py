import streamlit as st
import httpx as http
import json
import matplotlib.pyplot as plt

url1 = "http://localhost:9000/estudiante"
url2 = "http://localhost:9000/estudiantes"
url3 = "http://localhost:9000/info"

# imprime y rellena la tabla con los datos
def generar_tabla(lista):
    col_nombre,col_curso, col_email,col_calificacion = st.columns(4)
    col_nombre.write("**Nombre**")
    col_curso.write("**Curso**")
    col_email.write("**Email**")
    col_calificacion.write("**Calificación**")

    for a in lista:
        col_nombre.write(a["nombre"])
        col_curso.write(a["curso"])
        col_email.write(a["email"])
        col_calificacion.write(a["calificacion"])

tab_op1, tab_op2, tab_op3 = st.tabs([
    "Alta Estudiante",
    "Búsqueda por rango",
    "Grafico de barras"
])

# alta de estudiantes
with tab_op1:
    nombre = st.text_input("Nombre")
    curso = st.text_input("Curso")
    email = st.text_input("Email")
    califiacion = st.number_input("Calificación", value=0, max_value=10, min_value=0)
    boton = st.button("Guardar")

    if boton and nombre:
        datos_json = {
            "nombre": nombre,
            "curso": curso,
            "email": email,
            "calificacion": califiacion
        }
        resp = http.post(f"{url1}", json = datos_json )
        if resp.status_code >= 400:
            data = resp.json()
            st.warning(f"Error: {resp.status_code},  {json.loads(data["detail"])}")
        else:
            st.success(f"Estudiante guardado. {resp.json()}")
    elif boton and not nombre:
        st.warning("Debe introducir un Nombre")

# busqueda por rango de notas
with tab_op2:
    nota_min = st.number_input("Nota min", value=0, max_value=10, min_value=0)
    nota_max = st.number_input("Nota max", value=0, max_value=10, min_value=0)
    boton = st.button("Buscar")
    if boton and nota_min and nota_max:
        resp = http.get(f"{url2}/{nota_min}/{nota_max}")
        estudiantes = resp.json()

        generar_tabla(estudiantes)
        st.success(f"Encontrados: {len(estudiantes)}")

# grafico
with tab_op3:
    resp = http.get(f"{url3}")
    infos = resp.json()

    cursos = [i["curso"] for i in infos]
    media = [i["media"] for i in infos]

    plt.bar(cursos, media)
    plt.title("Nota media por curso")
    plt.xlabel("Cursos")
    plt.ylabel("Nota Media")
    plt.ylim(0, 10)
    plt.xticks(rotation=30, ha="center")
    st.pyplot(plt)