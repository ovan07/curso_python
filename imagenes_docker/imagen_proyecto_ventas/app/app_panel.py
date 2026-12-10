import streamlit as st
import httpx as http
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date

url = "http://localhost:8000"

st.set_page_config(
    page_title="Panel de ventas",
    page_icon="📊",
    layout="wide"
)

# acceso al API con cache,
# para evitar que demore la carga de la pagina despues de la 1ra carga
@st.cache_data(ttl=600, show_spinner=False)
def api_get(ruta, params = None):
    request = http.get(f"{url}{ruta}", params=params)
    request.raise_for_status()
    return request.json()

# formato español: 1.234,56 €
def eur(valor: float) -> str:
    return f"{valor:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")

# tabla con los datos del cliente y su producto
def tabla_ventas(ventas, productos, clientes) -> pd.DataFrame:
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

# grafico de lineas
def grafico_lineas(x, y1, y2, x_label, y_label, legend1 = None, legend2 = None):
    color_texto = "#808495"

    fig, ax = plt.subplots(figsize=(10,5), dpi=150)
    ax.plot(x, y1, marker="o", label=legend1)
    ax.plot(x, y2, marker="s", label=legend2)

    fig.patch.set_facecolor("none")
    ax.set_facecolor("none")
    # ax.set_title("title")
    ax.set_xlabel(x_label, color=color_texto)
    ax.set_ylabel(y_label, color=color_texto, rotation=90)
    ax.tick_params(axis="both", colors=color_texto)
    ax.tick_params(axis="x", rotation=15)
    ax.grid(axis="both", color=color_texto, linestyle="--", alpha=0.5)
    ax.legend()
    ax.set_axisbelow(True)

    for spine in ax.spines.values():
        spine.set_edgecolor(color_texto)

    fig.tight_layout()

    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

# grafico de barras
def grafico_barras(x, y, x_label, y_label):
    color_texto = "#808495"

    fig, ax = plt.subplots(figsize=(10,5), dpi=150)
    ax.bar(x, y)

    fig.patch.set_facecolor("none")
    ax.set_facecolor("none")
    # ax.set_title("title")
    ax.set_xlabel(x_label, color=color_texto)
    ax.set_ylabel(y_label, color=color_texto)
    ax.tick_params(axis="both", colors=color_texto)
    ax.tick_params(axis="x", rotation=15)
    ax.grid(axis="y", color=color_texto, linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)

    for spine in ax.spines.values():
        spine.set_edgecolor(color_texto)

    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


productos = api_get("/productos")
clientes = api_get("/clientes")
ventas_todas = api_get("/ventas")

tab_resumen, tab_ventas, tab_clientes, tab_productos = st.tabs(["Resumen", "Ventas", "Clientes", "Productos"])

fechas = pd.to_datetime([v["fecha"] for v in ventas_todas])
f_min = fechas.min().date()
f_max = fechas.max().date()

if not ventas_todas:
    with tab_resumen:
        st.info("Todavía no hay ventas registradas.")
    st.stop()

#------------------ Barra lateral ------------------#
with st.sidebar:
    st.header("Filtros")
    lista_categoria = {p["categoria"] for p in productos}

    rango = st.date_input("Rango de fechas", value=(f_min, f_max), min_value=f_min, max_value=max(f_max, date.today()))
    categoria = st.selectbox("Categoría", ["Todas"] + sorted(lista_categoria))
    top_n = st.number_input("Elementos en los Tops", value=5, min_value=3, max_value=10)

    # si no ha seleccionado la fecha final, evitar calcular para que no de error
    if len(rango) != 2:
        with tab_resumen:
            st.info("Selecciona también la fecha final del rango.")
        st.stop()

    parametros = {"desde": rango[0].isoformat(), "hasta": rango[1].isoformat()}
    if categoria != "Todas":
        parametros["categoria"] = categoria

    # borra la cache y se vuelven a pedir los datos a las apis
    if st.sidebar.button("Refrescar cache"):
        st.cache_data.clear()
        st.rerun()

# datos ya filtrados, desde los endpoints:
resumen = api_get("/estadisticas/resumen", parametros)
por_mes = api_get("/estadisticas/ventas-mes", parametros)
por_categoria = api_get("/estadisticas/por-categoria", parametros)
top_productos = api_get("/estadisticas/top-productos", {**parametros, "limit": top_n})
top_clientes = api_get("/estadisticas/top-clientes", {**parametros, "limit": top_n})
ventas = api_get("/ventas", {"desde": parametros["desde"], "hasta": parametros["hasta"]})


st.title("📊 Panel de ventas")
st.caption(f"{rango[0]:%d/%m/%Y} – {rango[1]:%d/%m/%Y} · Categoría: {categoria}")

if resumen["n_ventas"] == 0:
    for pestana in (tab_resumen, tab_ventas):
        with pestana:
            st.warning("No hay ventas con los filtros seleccionados.")
    st.stop()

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

    nueva_venta = st.toggle("Añadir nueva venta")
    if nueva_venta:
        # las lineas tendran esta forma: {producto_id: cantidad}
        carrito = st.session_state.setdefault("carrito", {})
        prod = {p["id"]: p for p in productos}
        cli = {c["id"]: c["nombre"] for c in clientes}

        def etiqueta(id):
            p = prod[id]
            stock = f" · stock {p['stock']}" if p["tipo"] == "fisico" else " · digital"
            return f"{p['nombre']} · {eur(p['precio'])}{stock}"


        cliente_id = st.selectbox("Cliente", list(cli), format_func=lambda id: cli[id])
        producto_id = st.selectbox("Producto", list(prod), format_func=etiqueta)
        cantidad = st.number_input("Cantidad", min_value=1, value=1)

        if st.button("Añadir línea"):
            carrito[producto_id] = int(carrito.get(producto_id, 0)) + cantidad

        filas = [
            {
                "Producto": prod[id]["nombre"],
                "Cantidad": cant,
                "Precio unit.": prod[id]["precio"],
                "Subtotal": round(cant * prod[id]["precio"], 2)
            } for id, cant in carrito.items()
        ]

        st.dataframe(pd.DataFrame(filas),
                     hide_index=True,
                     width="stretch",
                     column_config={"Precio unit.": st.column_config.NumberColumn(format="%.2f €"),
                                    "Subtotal": st.column_config.NumberColumn(format="%.2f €")})
        st.write(f"**Total: {eur(sum(f['Subtotal'] for f in filas))}**")

        for i, c in carrito.items():
            if prod[i]["tipo"] == "fisico" and c > prod[i]["stock"]:
                st.warning(f"Stock insuficiente de {prod[i]['nombre']}: pides {c} y hay {prod[i]['stock']}.")

        b1, b2 = st.columns([1, 4])
        if b2.button("Vaciar"):
            carrito.clear()
            st.rerun()

        if b1.button("Registrar venta", type="primary"):
            if not carrito:
                st.info("Añade al menos un producto a la venta.")
                st.stop()

            datos_json = {
                "cliente_id": cliente_id,
                "lineas": [
                    {
                        "producto_id": i,
                        "cantidad": c
                    } for i, c in carrito.items()
                ]
            }

            resp = http.post(f"{url}/venta", json=datos_json)
            if resp.status_code >= 400:
                data = resp.json()
                st.warning(f"Error: {resp.status_code},  {data.get("detail", data)}")
            else:
                st.toast(f"Venta registrada.", duration="long")
                carrito.clear()
                st.cache_data.clear()  # para que las tablas y graficos recojan los nuevos datos
                st.rerun()


#------------------ 3ra pestaña ------------------#
with tab_clientes:
    st.dataframe(clientes)

    nuevo_cliente = st.toggle("Añadir nuevo cliente")
    if nuevo_cliente:
        nombre = st.text_input("Nombre")
        email = st.text_input("Email")
        ciudad = st.text_input("Ciudad")
        fecha = date.today().isoformat()

        if st.button("Guardar", key="clie_key", type="primary") and nombre:
            datos_json2 = {
                "nombre": nombre,
                "email": email,
                "ciudad": ciudad,
                "fecha_alta": fecha
            }
            resp = http.post(f"{url}/cliente", json=datos_json2)
            if resp.status_code >= 400:
                data = resp.json()
                st.warning(f"Error: {resp.status_code},  {data.get("detail", data)}")
            else:
                st.toast(f"Cliente guardado.", duration="long")
                st.cache_data.clear()  # para que las tablas y graficos recojan los nuevos datos
                st.rerun()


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
        stock, peso_kg = "", ""
        tamano_mb, licencia = "", ""

        if tipo_producto == "Fisico":
            tipo = "fisico"
            stock = st.number_input("Stock" , value=0)
            peso_kg = st.number_input("Peso KG")
            api_producto = "/producto_fisico"

        elif tipo_producto == "Digital":
            tipo = "digital"
            tamano_mb = st.number_input("Tamaño MB", value=0)
            licencia = st.selectbox("licencia", ["personal", "comercial"])
            api_producto = "/producto_digital"

        if st.button("Guardar", key="prod_key", type="primary") and nombre:
            datos_json3 = {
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
            resp = http.post(f"{url}{api_producto}", json=datos_json3)

            if resp.status_code >= 400:
                data = resp.json()
                st.warning(f"Error: {resp.status_code},  {data.get("detail", data)}")
            else:
                st.toast(f"Producto guardado.", duration="long")
                st.cache_data.clear()  # para que las tablas y graficos recojan los nuevos datos
                st.rerun()