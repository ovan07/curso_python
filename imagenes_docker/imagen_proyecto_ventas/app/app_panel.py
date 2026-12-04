import streamlit as st
import httpx as http
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import json
from datetime import date

url = "http://localhost:8005"

st.set_page_config(
    page_title="Panel de ventas",
    page_icon="📊",
    layout="wide"
)

def eur(valor: float) -> str:   # Formato español: 1.234,56 €
    return f"{valor:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")

def tabla_ventas(ventas, productos, clientes) -> pd.DataFrame:  # se crea una tabla con los datos del cliente y su producto
    prod = {p["id"]: p for p in productos}
    cli = {c["id"]: c["nombre"] for c in clientes}
    filas = []
    for v in ventas:
        for l in v["lineas"]:
            p = prod[l["producto_id"]]
            filas.append({
                "Venta": v["id"],
                "Fecha": v["fecha"],
                "Cliente": cli.get(v["cliente_id"], f"#{v['cliente_id']}"),
                "Producto": p["nombre"],
                "Categoría": p["categoria"],
                "Tipo": p["tipo"],
                "Cantidad": l["cantidad"],
                "Precio unit.": l["precio_unitario"],
                "Subtotal": l["subtotal"],
            })
    df = pd.DataFrame(filas)
    if not df.empty:
        df["Fecha"] = pd.to_datetime(df["Fecha"])
    return df

def grafico_lineas(x, y1, y2, x_label, y_label, legend1 = None, legend2 = None):
    color_texto = "#808495"

    fig, ax = plt.subplots()
    ax.plot(x, y1, marker="o", label=legend1)
    ax.plot(x, y2, marker="s", label=legend2)

    fig.patch.set_facecolor("none")
    ax.set_facecolor("none")

    # ax.set_title("Evolución mensual")
    ax.set_xlabel(x_label, color=color_texto)
    ax.set_ylabel(y_label, color=color_texto)
    ax.tick_params(axis="both", colors=color_texto)
    ax.tick_params(axis="x", rotation=15)
    ax.legend()
    ax.grid()

    for spine in ax.spines.values():
        spine.set_edgecolor(color_texto)

    st.pyplot(fig)
    plt.close(fig)

    # df_mes = pd.DataFrame(por_mes).melt(id_vars="mes", value_vars=["ingresos", "beneficio"], var_name="Concepto", value_name="€")
    # fig = px.line(df_mes, x="mes", y="€", color="Concepto", markers=True,
    #               labels={"mes": "Mes"})
    # st.plotly_chart(fig, width="stretch")

def grafico_barras(x, y, x_label, y_label):
    color_texto = "#808495"

    fig, ax = plt.subplots()
    ax.bar(x, y)

    fig.patch.set_facecolor("none")
    ax.set_facecolor("none")

    ax.set_xlabel(x_label, color=color_texto)
    ax.set_ylabel(y_label, color=color_texto)
    ax.tick_params(axis="both", colors=color_texto)
    ax.tick_params(axis="x", rotation=15)
    ax.grid(axis="y", color=color_texto, linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)

    for spine in ax.spines.values():
        spine.set_edgecolor(color_texto)

    st.pyplot(fig)
    plt.close(fig)

    # df_cat = pd.DataFrame(por_categoria)
    # fig = px.bar(df_cat, x="categoria", y="ingresos", color="margen_pct",
    #              labels={"categoria": "Categoría", "ingresos": "Ingresos (€)", "margen_pct": "Margen %"},
    #              color_continuous_scale="Blues")
    # st.plotly_chart(fig, width="stretch")
    #
    # df_prod = pd.DataFrame(top_productos).sort_values("ingresos")
    # fig = px.bar(df_prod, x="ingresos", y="producto", orientation="h", hover_data=["unidades", "categoria"],
    #              labels={"ingresos": "Ingresos (€)", "producto": ""})
    # st.plotly_chart(fig, width="stretch")
    #
    # df_cli = pd.DataFrame(top_clientes).sort_values("ingresos")
    # fig = px.bar(df_cli, x="ingresos", y="cliente", orientation="h", hover_data=["compras"], labels={"ingresos": "Ingresos (€)", "cliente": ""})
    # st.plotly_chart(fig, width="stretch")

productos = http.get(f"{url}/productos").json()
clientes = http.get(f"{url}/clientes").json()
ventas_todas = http.get(f"{url}/ventas").json()

fechas = pd.to_datetime([v["fecha"] for v in ventas_todas])
f_min = fechas.min().date()
f_max = fechas.max().date()


#------------------ Barra lateral ------------------#
with st.sidebar:
    st.header("Filtros")
    lista_categoria = {p["categoria"] for p in productos}

    rango = st.date_input("Rango de fechas", value=(f_min, f_max), min_value=f_min, max_value=max(f_max, date.today()))
    categoria = st.selectbox("Categoría", ["Todas"] + sorted(lista_categoria))
    top_n = st.number_input("Elementos en los Tops", value=5, min_value=3, max_value=10)

    parametros = {"desde": rango[0].isoformat(), "hasta": rango[1].isoformat()}
    if categoria != "Todas":
        parametros["categoria"] = categoria

# datos ya filtrados, desde los endpoints:
resumen = http.get(f"{url}/estadisticas/resumen", params = parametros).json()
por_mes = http.get(f"{url}/estadisticas/ventas-mes", params = parametros).json()
por_categoria = http.get(f"{url}/estadisticas/por-categoria", params = parametros).json()
top_productos = http.get(f"{url}/estadisticas/top-productos", params = {**parametros, "limit": top_n}).json()
top_clientes = http.get(f"{url}/estadisticas/top-clientes", params = {**parametros, "limit": top_n}).json()
ventas = http.get(f"{url}/ventas", params = {"desde": parametros["desde"], "hasta": parametros["hasta"]}).json()


st.title("📊 Panel de ventas")
st.caption(f"{rango[0]:%d/%m/%Y} – {rango[1]:%d/%m/%Y} · Categoría: {categoria}")

tab_resumen, tab_ventas, tab_clientes, tab_productos = st.tabs(["Resumen", "Ventas", "Clientes", "Productos"])


#------------------ 1er pestaña ------------------#
with tab_resumen:
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Ingresos", eur(resumen["ingresos"]))
    col2.metric("Beneficio", eur(resumen["beneficio"]))
    col3.metric("Margen", f"{resumen['margen_pct']:.1f} %".replace(".", ","))
    col4.metric("Ventas", resumen["n_ventas"])
    col5.metric("Ingreso medio", eur(resumen["ingreso_medio"]))

    st.subheader("Evolución mensual")
    # grafico de lineas
    mes = [pm["mes"] for pm in por_mes]
    ingresos = [pm["ingresos"] for pm in por_mes]
    beneficios = [pm["beneficio"] for pm in por_mes]

    grafico_lineas(mes,ingresos,beneficios,"Mes","€","Ingresos","Beneficios")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Ingresos por categoría")
        pc_categoria = [pc["categoria"] for pc in por_categoria]
        pc_ingresos = [pc["ingresos"] for pc in por_categoria]
        # renderiza el grafico
        grafico_barras(pc_categoria, pc_ingresos, "Categoría", "Ingresos (€)")

    with col2:
        st.subheader(f"Top {top_n} productos")
        tb_productos = [tp["producto"] for tp in top_productos]
        tb_ingresos = [tp["ingresos"] for tp in top_productos]
        # renderiza el grafico
        grafico_barras(tb_productos, tb_ingresos, "Productos", "Ingresos (€)")

    st.subheader(f"Top {top_n} clientes")
    tb_clientes = [tc["cliente"] for tc in top_clientes]
    tb_ingresos = [tc["ingresos"] for tc in top_clientes]
    # renderiza el grafico
    grafico_barras(tb_clientes, tb_ingresos, "Clientes", "Ingresos (€)")

#------------------ 2da pestaña ------------------#
with tab_ventas:
    df = tabla_ventas(ventas, productos, clientes)
    if categoria != "Todas":
        df = df[df["Categoría"] == categoria]

    tipo_busqueda = st.radio("**Busqueda por:**", ["Cliente", "Producto"], index=None, horizontal=True)

    if tipo_busqueda == "Cliente":
        input_cliente = st.text_input("Buscar por cliente")
        if input_cliente:
            df = df[df["Cliente"].str.contains(input_cliente, case=False, regex=False)]

    elif tipo_busqueda == "Producto":
        input_producto = st.text_input("Buscar por producto")
        if input_producto:
            df = df[df["Producto"].str.contains(input_producto, case=False, regex=False)]


    st.caption(f"{len(df)} líneas · {eur(df['Subtotal'].sum())}")
    st.dataframe(
        df.sort_values("Fecha", ascending=False),
        hide_index=True,
        width="stretch",
        column_config={
            "Fecha": st.column_config.DatetimeColumn(format="DD/MM/YYYY HH:mm"),
            "Precio unit.": st.column_config.NumberColumn(format="%.2f €"),
            "Subtotal": st.column_config.NumberColumn(format="%.2f €"),
        },
    )

#------------------ 3ra pestaña ------------------#
with tab_clientes:
    st.dataframe(clientes)

    nuevo_cliente = st.toggle("Añadir nuevo cliente")
    if nuevo_cliente:
        nombre = st.text_input("Nombre")
        email = st.text_input("Email")
        ciudad = st.text_input("Ciudad")
        fecha = date.today().isoformat()

        if st.button("Guardar", key="clie_key") and nombre:
            datos_json = {
                "nombre": nombre,
                "email": email,
                "ciudad": ciudad,
                "fecha_alta": fecha
            }
            resp = http.post(f"{url}/cliente", json=datos_json)
            if resp.status_code >= 400:
                data = resp.json()
                st.warning(f"Error: {resp.status_code},  {data.get("detail", data)}")
            else:
                st.success(f"Cliente guardado.")


#------------------ 4ta pestaña ------------------#
with tab_productos:
    st.dataframe(productos)

    nuevo_producto = st.toggle("Añadir nuevo Producto")
    if nuevo_producto:
        tipo_producto = st.radio("Tipo Producto:", ["Fisico", "Digital"], horizontal=True)

        nombre = st.text_input("Nombre")
        categoria = st.text_input("Categoria")
        precio = st.number_input("Precio")
        coste = st.number_input("Coste")

        if tipo_producto == "Fisico":
            tipo = "fisico"
            stock = st.number_input("Stock" , value=0)
            peso_kg = st.number_input("Peso KG")

        elif tipo_producto == "Digital":
            tipo = "digital"
            tamano_mb = st.number_input("Tamaño MB", value=0)
            licencia = st.selectbox("licencia", ["personal", "comercial"])

        if st.button("Guardar", key="prod_key") and nombre:
            datos_json = {
                "nombre": nombre,
                "categoria": categoria,
                "tipo": tipo,
                "precio": precio,
                "coste": coste,
                "stock": stock,
                "peso_kg": peso_kg,
                "tamano_mb": tamano_mb,
                "licencia": licencia
            }