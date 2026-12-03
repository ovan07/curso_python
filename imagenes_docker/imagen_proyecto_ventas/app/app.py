import os
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from datetime import date

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Panel de ventas",
    page_icon="📊",
    layout="wide"
)


# ---------- acceso a la API (con caché) ---------- #
@st.cache_data(ttl=60, show_spinner=False)
def api_get(ruta: str, params: dict | None = None):
    respuesta = requests.get(f"{API_URL}{ruta}", params=params, timeout=10)
    respuesta.raise_for_status()
    return respuesta.json()


def eur(valor: float) -> str:
    # Formato español: 1.234,56 €
    return f"{valor:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")


def tabla_ventas(ventas, productos, clientes) -> pd.DataFrame:
    # Aplana las ventas: una fila por línea, con nombres de producto y cliente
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


# ---------- carga inicial ---------- #
try:
    ventas_todas = api_get("/ventas")
    productos = api_get("/productos")
    clientes = api_get("/clientes")
except requests.RequestException:
    st.error(f"No se puede conectar con la API en {API_URL}. "
             "Comprueba que está arrancada o ajusta la variable API_URL.")
    st.stop()

if not ventas_todas:
    st.info("Todavía no hay ventas registradas.")
    st.stop()

fechas = pd.to_datetime([v["fecha"] for v in ventas_todas])
f_min, f_max = fechas.min().date(), fechas.max().date()

# ---------- filtros ---------- #
st.sidebar.header("Filtros")
rango = st.sidebar.date_input("Rango de fechas", value=(f_min, f_max),
                              min_value=f_min, max_value=max(f_max, date.today()))
categorias = ["Todas"] + sorted({p["categoria"] for p in productos})
categoria = st.sidebar.selectbox("Categoría", categorias)
top_n = st.sidebar.slider("Elementos en los rankings", 3, 10, 5)
if st.sidebar.button("Actualizar datos"):
    st.cache_data.clear()
    st.rerun()

if len(rango) != 2:
    st.info("Selecciona también la fecha final del rango.")
    st.stop()

params = {"desde": rango[0].isoformat(), "hasta": rango[1].isoformat()}
if categoria != "Todas":
    params["categoria"] = categoria

# ---------- datos filtrados ---------- #
try:
    resumen = api_get("/estadisticas/resumen", params)
    por_mes = api_get("/estadisticas/ventas-mes", params)
    por_categoria = api_get("/estadisticas/por-categoria", params)
    top_productos = api_get("/estadisticas/top-productos", {**params, "limit": top_n})
    top_clientes = api_get("/estadisticas/top-clientes", {**params, "limit": top_n})
    ventas = api_get("/ventas", {"desde": params["desde"], "hasta": params["hasta"]})
except requests.RequestException as e:
    st.error(f"Error al consultar la API: {e}")
    st.stop()

st.title("📊 Panel de ventas")
st.caption(f"{rango[0]:%d/%m/%Y} – {rango[1]:%d/%m/%Y} · Categoría: {categoria}")

if resumen["n_ventas"] == 0:
    st.warning("No hay ventas con los filtros seleccionados.")
    st.stop()

tab_resumen, tab_ventas = st.tabs(["Resumen", "Ventas"])

# ---------- pestaña resumen ---------- #
with tab_resumen:
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Ingresos", eur(resumen["ingresos"]))
    k2.metric("Beneficio", eur(resumen["beneficio"]))
    k3.metric("Margen", f"{resumen['margen_pct']:.1f} %".replace(".", ","))
    k4.metric("Ventas", resumen["n_ventas"])
    k5.metric("Ticket medio", eur(resumen["ticket_medio"]))

    st.subheader("Evolución mensual")
    df_mes = pd.DataFrame(por_mes).melt(id_vars="mes", value_vars=["ingresos", "beneficio"],
                                        var_name="Concepto", value_name="€")
    fig = px.line(df_mes, x="mes", y="€", color="Concepto", markers=True,
                  labels={"mes": "Mes"})
    st.plotly_chart(fig, width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Ingresos por categoría")
        df_cat = pd.DataFrame(por_categoria)
        fig = px.bar(df_cat, x="categoria", y="ingresos", color="margen_pct",
                     labels={"categoria": "Categoría", "ingresos": "Ingresos (€)",
                             "margen_pct": "Margen %"},
                     color_continuous_scale="Blues")
        st.plotly_chart(fig, width="stretch")
    with c2:
        st.subheader(f"Top {top_n} productos")
        df_prod = pd.DataFrame(top_productos).sort_values("ingresos")
        fig = px.bar(df_prod, x="ingresos", y="producto", orientation="h",
                     hover_data=["unidades", "categoria"],
                     labels={"ingresos": "Ingresos (€)", "producto": ""})
        st.plotly_chart(fig, width="stretch")

    st.subheader(f"Top {top_n} clientes")
    df_cli = pd.DataFrame(top_clientes).sort_values("ingresos")
    fig = px.bar(df_cli, x="ingresos", y="cliente", orientation="h",
                 hover_data=["compras"], labels={"ingresos": "Ingresos (€)", "cliente": ""})
    st.plotly_chart(fig, width="stretch")

# ---------- pestaña ventas ---------- #
with tab_ventas:
    df = tabla_ventas(ventas, productos, clientes)
    if categoria != "Todas":
        df = df[df["Categoría"] == categoria]

    busqueda = st.text_input("Buscar por cliente o producto")
    if busqueda:
        patron = busqueda.strip()
        df = df[df["Cliente"].str.contains(patron, case=False, regex=False)
                | df["Producto"].str.contains(patron, case=False, regex=False)]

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
    #st.download_button("Descargar CSV", df.to_csv(index=False).encode("utf-8-sig"), file_name="ventas.csv", mime="text/csv")
