import streamlit as st
import matplotlib.pyplot as plt
import plotly.express as px
import httpx as http
import pandas as pd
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


productos = http.get(f"{url}/productos").json()
clientes = http.get(f"{url}/clientes").json()
ventas_todas = http.get(f"{url}/ventas").json()

fechas = pd.to_datetime([v["fecha"] for v in ventas_todas])
f_min = fechas.min().date()
f_max = fechas.max().date()

lista_categoria = {p["categoria"] for p in productos}

if st.button("Ir a Agregar"):
    st.switch_page("app_agregar.py")

#------------------ Barra lateral ------------------#
with st.sidebar:
    st.header("Filtros")
    rango = st.date_input("Rango de fechas", value=(f_min, f_max), min_value=f_min, max_value=max(f_max, date.today()))
    categoria = st.selectbox("Categoría", ["Todas"] + sorted(lista_categoria))
    top_n = st.number_input("Elementos en los rankings", value=5, min_value=3, max_value=10)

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

tab_resumen, tab_ventas = st.tabs(["Resumen", "Ventas"])


#------------------ 1er pestaña ------------------#
with tab_resumen:
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Ingresos", eur(resumen["ingresos"]))
    col2.metric("Beneficio", eur(resumen["beneficio"]))
    col3.metric("Margen", f"{resumen['margen_pct']:.1f} %".replace(".", ","))
    col4.metric("Ventas", resumen["n_ventas"])
    col5.metric("Ticket medio", eur(resumen["ticket_medio"]))

    st.subheader("Evolución mensual")
    # grafico de lineas
    mes = [pm["mes"] for pm in por_mes]
    ingresos = [pm["ingresos"] for pm in por_mes]
    beneficios = [pm["beneficio"] for pm in por_mes]

    fig, ax = plt.subplots()
    ax.plot(mes, ingresos, marker="o", label="Ingresos")
    ax.plot(mes, beneficios, marker="s", label="Beneficios")

    #ax.set_title("Evolución mensual")
    ax.set_xlabel("Mes")
    ax.set_ylabel("€")
    ax.legend()
    ax.grid()
    st.pyplot(fig)
    plt.close(fig)



    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Ingresos por categoría")
        pc_categoria = [pc["categoria"] for pc in por_categoria]
        pc_ingresos = [pc["ingresos"] for pc in por_categoria]

        fig, ax = plt.subplots()
        ax.bar(pc_categoria, pc_ingresos)

        ax.set_xlabel("Categoría")
        ax.set_ylabel("Ingresos (€)")
        ax.grid(axis="y")

        st.pyplot(fig)
        plt.close(fig)

    with col2:
        st.subheader(f"Top {top_n} productos")
        tb_productos = [tp["producto"] for tp in top_productos]
        tb_ingresos = [tp["ingresos"] for tp in top_productos]
        # df_prod = pd.DataFrame(top_productos).sort_values("ingresos")
        # fig = px.bar(df_prod, x="ingresos", y="producto", orientation="h", hover_data=["unidades", "categoria"],
        #              labels={"ingresos": "Ingresos (€)", "producto": ""})
        # st.plotly_chart(fig, width="stretch")

        fig, ax = plt.subplots()
        ax.bar(tb_productos, tb_ingresos)

        ax.set_xlabel("Productos")
        ax.set_ylabel("Ingresos (€)")
        ax.grid(axis="y")

        st.pyplot(fig)
        plt.close(fig)

    st.subheader(f"Top {top_n} clientes")
    # df_cli = pd.DataFrame(top_clientes).sort_values("ingresos")
    # fig = px.bar(df_cli, x="ingresos", y="cliente", orientation="h", hover_data=["compras"],
    #              labels={"ingresos": "Ingresos (€)", "cliente": ""})
    # st.plotly_chart(fig, width="stretch")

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