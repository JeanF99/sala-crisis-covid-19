from datetime import timedelta
from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Sala de crisis COVID-19", layout="wide")
st.title("Sala de crisis COVID-19")

ruta_por_defecto = Path(__file__).resolve().parents[1] / "data/warehouse/covid.duckdb"
ruta = Path(st.sidebar.text_input("Archivo DuckDB", str(ruta_por_defecto))).expanduser()
if not ruta.is_file():
    st.info("Indica la ruta del archivo covid.duckdb generado en Colab.")
    st.stop()


def consultar(sql, parametros=None):
    with duckdb.connect(str(ruta), read_only=True) as dw:
        return dw.execute(sql, parametros or []).df()


try:
    fechas = consultar("SELECT min(fecha) AS desde, max(fecha) AS hasta FROM dim_fecha")
    primer_dia = fechas.at[0, "desde"].date()
    ultimo_dia = fechas.at[0, "hasta"].date()
    ejemplo = consultar("""
        SELECT territorio_id, fecha
        FROM v_covid_tablero
        WHERE casos_suprimidos OR fallecidos_suprimidos
        ORDER BY fecha DESC, territorio_id
        LIMIT 1
    """)
except (duckdb.Error, ValueError, AttributeError) as error:
    st.error(f"No se pudo abrir el Data Warehouse completo: {error}")
    st.stop()

st.caption(f"Fecha de corte de los datos · {ultimo_dia:%d-%m-%Y}")

niveles = {
    "Regiones de Chile": """country_region = 'Chile' AND province_state IS NOT NULL
        AND admin2 IS NULL AND lower(trim(province_state)) <> 'unknown'""",
    "Mundial": "province_state IS NULL AND admin2 IS NULL",
}
ejemplo_tipo = "Demostración de supresión"
if not ejemplo.empty:
    niveles[ejemplo_tipo] = "territorio_id = ?"

nivel = st.sidebar.selectbox("Vista geográfica", list(niveles))
filtro = niveles[nivel]
parametros = [int(ejemplo.at[0, "territorio_id"])] if nivel == ejemplo_tipo else []
territorios = consultar(f"""
    SELECT territorio_id,
           concat_ws(' / ', country_region, province_state, admin2) AS nombre
    FROM dim_territorio
    WHERE {filtro}
    ORDER BY nombre, territorio_id
""", parametros)
nombres = dict(zip(territorios["territorio_id"], territorios["nombre"]))

fin = min(ultimo_dia, pd.Timestamp("2022-02-28").date())
inicio = max(primer_dia, fin - timedelta(days=39))
if nivel == ejemplo_tipo:
    inicio = fin = ejemplo.at[0, "fecha"].date()

rango = st.sidebar.date_input("Período", (inicio, fin),
                              min_value=primer_dia, max_value=ultimo_dia,
                              key=f"rango_{nivel}")
if len(rango) != 2:
    st.info("Selecciona las dos fechas del período.")
    st.stop()
desde, hasta = rango

ids = list(nombres)
if not ids:
    st.info("No hay territorios disponibles para esta vista.")
    st.stop()
id_preferido = next((i for i in ids if nombres[i] == "Chile / Biobio"), ids[0])
territorio_id = int(st.sidebar.selectbox(
    "Territorio de los indicadores y la tendencia", ids,
    index=ids.index(id_preferido), format_func=nombres.get,
))
st.subheader(nombres[territorio_id])

inicio_calculo = desde - timedelta(days=14)
serie = consultar("""
    SELECT fecha, casos_visibles, fallecidos_visibles,
           casos_suprimidos, fallecidos_suprimidos, casos_por_100k
    FROM v_covid_tablero
    WHERE territorio_id = ? AND fecha BETWEEN ? AND ?
    ORDER BY fecha
""", [territorio_id, inicio_calculo, hasta])
serie["fecha"] = pd.to_datetime(serie["fecha"])
serie = serie.set_index("fecha").reindex(pd.date_range(inicio_calculo, hasta))
serie["media_7d"] = serie["casos_por_100k"].rolling(7, min_periods=7).mean()
anterior = serie["media_7d"].shift(7)
crecimiento = 100 * (serie["media_7d"] / anterior.where(anterior.gt(0)) - 1)
cumple = serie["media_7d"].gt(5) & crecimiento.ge(25)
activa = bool(cumple.iloc[-2:].all()) if crecimiento.iloc[-2:].notna().all() else None

periodo = serie.loc[pd.Timestamp(desde):pd.Timestamp(hasta)]
tarjetas = st.columns(3)
for tarjeta, metrica, etiqueta in zip(
    tarjetas, ("casos", "fallecidos"), ("Casos", "Fallecidos")
):
    valores = periodo[f"{metrica}_visibles"]
    suprimidos = int(periodo[f"{metrica}_suprimidos"].eq(True).sum())
    faltantes = int(valores.isna().sum()) - suprimidos
    total = valores.sum(min_count=1)
    titulo = f"{etiqueta} visibles" if suprimidos or faltantes else etiqueta
    descripcion = f"{suprimidos} días suprimidos · {faltantes} días sin dato"
    texto_total = f"{total:,.0f}" if pd.notna(total) else "Suprimido" if suprimidos else "Sin dato"
    tarjeta.metric(titulo, texto_total)
    tarjeta.caption(descripcion)

estado = "No evaluable" if activa is None else "Activa" if activa else "Inactiva"
tarjetas[2].metric("Alerta al cierre", estado)
tarjetas[2].caption("Más de 5 casos por 100.000 y alza semanal ≥25 %, dos días seguidos.")

if periodo["media_7d"].notna().any():
    st.markdown("**Casos por 100.000 habitantes · Media móvil de 7 días**")
    st.line_chart(periodo["media_7d"])
else:
    st.info("La tendencia necesita siete días consecutivos con tasas visibles.")

st.subheader(f"Mapa y ranking del {hasta:%d-%m-%Y}")
corte = consultar(f"""
    SELECT concat_ws(' / ', country_region, province_state, admin2) AS territorio,
           latitud, longitud, casos_por_100k,
           casos_visibles, fallecidos_visibles, casos_suprimidos, fallecidos_suprimidos
    FROM v_covid_tablero
    WHERE fecha = ? AND ({filtro})
    ORDER BY casos_por_100k DESC NULLS LAST, territorio
""", [hasta, *parametros])

if nivel == "Mundial":
    st.caption("Cobertura parcial. Se incluyen entidades con un reporte sin desglose.")
st.caption("Los días sin dato o con supresión quedan fuera de los totales visibles y de las tasas.")

ubicables = (
    corte["latitud"].between(-90, 90) & corte["longitud"].between(-180, 180)
    & corte["casos_por_100k"].notna()
)
st.caption(f"{ubicables.sum()} puntos en el mapa · {len(corte)} territorios con reporte")
if ubicables.any():
    fig = px.scatter_geo(
        corte.loc[ubicables], lat="latitud", lon="longitud",
        hover_name="territorio", color="casos_por_100k",
        color_continuous_scale="YlOrRd",
        labels={"casos_por_100k": "Casos por 100.000"},
    )
    fig.update_traces(marker={"size": 9})
    if nivel == "Regiones de Chile":
        fig.update_geos(scope="south america", fitbounds="locations")
    fig.update_layout(height=520, margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No hay tasas visibles con coordenadas en esta fecha.")

tabla = corte[["territorio"]].rename(columns={"territorio": "Territorio"})
tabla["Casos por 100.000"] = (
    corte["casos_por_100k"].round(2).astype("string").fillna("Sin dato")
    .mask(corte["casos_suprimidos"], "Suprimido")
)
for metrica, etiqueta in [("casos", "Casos"), ("fallecidos", "Fallecidos")]:
    tabla[etiqueta] = (
        corte[f"{metrica}_visibles"].astype("Int64").astype("string").fillna("Sin dato")
        .mask(corte[f"{metrica}_suprimidos"], "Suprimido")
    )
st.dataframe(tabla, hide_index=True, use_container_width=True)

