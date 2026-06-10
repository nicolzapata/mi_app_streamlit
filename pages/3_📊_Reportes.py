import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import date, timedelta
import io

st.set_page_config(page_title="Reportes", page_icon="📊", layout="wide")
st.title("📊 Dashboards y Reportes")

st.image("https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800&h=200&fit=crop",
         caption="Panel de Reportes", use_container_width=True)

# ── Datos de ejemplo ──────────────────────────────────────────────────────────
@st.cache_data
def cargar_ventas_mensuales():
    meses = pd.date_range(start="2024-01-01", periods=12, freq="MS")
    ventas = [18200000, 21500000, 19800000, 24300000, 22700000, 27100000,
              25400000, 29800000, 26500000, 31200000, 28900000, 35600000]
    clientes = [120, 135, 128, 150, 143, 162, 158, 175, 168, 189, 180, 210]
    productos = [340, 410, 385, 460, 430, 510, 490, 560, 520, 590, 570, 680]
    return pd.DataFrame({"Fecha": meses, "Ventas": ventas,
                         "Clientes": clientes, "Productos_Vendidos": productos})

df = cargar_ventas_mensuales()

st.divider()

# ── Selector de rango de fechas ───────────────────────────────────────────────
st.subheader("🗓️ Rango de Fechas")
col_d1, col_d2 = st.columns(2)
with col_d1:
    fecha_inicio = st.date_input("Fecha inicio", value=date(2024, 1, 1),
                                  min_value=date(2024, 1, 1), max_value=date(2024, 12, 1))
with col_d2:
    fecha_fin = st.date_input("Fecha fin", value=date(2024, 12, 1),
                               min_value=date(2024, 1, 1), max_value=date(2024, 12, 1))

if fecha_inicio > fecha_fin:
    st.warning("⚠️ La fecha de inicio no puede ser mayor que la fecha fin.")
    st.stop()

df_filtrado = df[(df["Fecha"].dt.date >= fecha_inicio) & (df["Fecha"].dt.date <= fecha_fin)]

st.divider()

# ── KPIs ──────────────────────────────────────────────────────────────────────
st.subheader("📌 Indicadores Clave (KPIs)")
col1, col2, col3 = st.columns(3)

ventas_total     = df_filtrado["Ventas"].sum()
ventas_anterior  = df["Ventas"].sum() - ventas_total if len(df_filtrado) < len(df) else None
clientes_total   = df_filtrado["Clientes"].sum()
productos_total  = df_filtrado["Productos_Vendidos"].sum()

with col1:
    delta_v = f"${ventas_anterior:,.0f} fuera del rango" if ventas_anterior else None
    st.metric("💰 Ventas Totales", f"${ventas_total:,.0f}",
              delta=f"+${df_filtrado['Ventas'].diff().mean():,.0f} promedio mensual")
with col2:
    st.metric("👥 Clientes Activos", f"{clientes_total:,}",
              delta=f"+{df_filtrado['Clientes'].diff().mean():.0f} promedio mensual")
with col3:
    st.metric("📦 Productos Vendidos", f"{productos_total:,}",
              delta=f"+{df_filtrado['Productos_Vendidos'].diff().mean():.0f} promedio mensual")

st.divider()

# ── Gráfico de líneas ─────────────────────────────────────────────────────────
st.subheader("📈 Evolución Mensual")

metrica = st.radio("Ver métrica:", ["Ventas", "Clientes", "Productos Vendidos"], horizontal=True)
col_map = {"Ventas": "Ventas", "Clientes": "Clientes", "Productos Vendidos": "Productos_Vendidos"}
col_sel = col_map[metrica]

fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(df_filtrado["Fecha"], df_filtrado[col_sel],
        marker="o", linewidth=2.5, color="steelblue", markersize=7, label=metrica)
ax.fill_between(df_filtrado["Fecha"], df_filtrado[col_sel], alpha=0.12, color="steelblue")

# Etiquetas en cada punto
for x, y in zip(df_filtrado["Fecha"], df_filtrado[col_sel]):
    label = f"${y/1e6:.1f}M" if col_sel == "Ventas" else f"{y:,}"
    ax.annotate(label, (x, y), textcoords="offset points", xytext=(0, 10),
                ha="center", fontsize=8, color="steelblue")

ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
ax.xaxis.set_major_locator(mdates.MonthLocator())
plt.xticks(rotation=30, ha="right")
ax.set_title(f"{metrica} por Mes", fontsize=14)
ax.set_ylabel(metrica)
ax.grid(axis="y", linestyle="--", alpha=0.5)
ax.legend()
plt.tight_layout()
st.pyplot(fig)
plt.close(fig)

st.divider()

# ── Descarga de reporte ───────────────────────────────────────────────────────
st.subheader("⬇️ Descargar Reporte")

@st.cache_data
def generar_csv(dataframe):
    df_export = dataframe.copy()
    df_export["Fecha"] = df_export["Fecha"].dt.strftime("%Y-%m")
    df_export["Ventas"] = df_export["Ventas"].apply(lambda x: f"${x:,.0f}")
    return df_export.to_csv(index=False).encode("utf-8")

csv = generar_csv(df_filtrado)

col_b1, col_b2 = st.columns([1, 3])
with col_b1:
    st.download_button(
        label="📥 Descargar CSV",
        data=csv,
        file_name=f"reporte_{fecha_inicio}_{fecha_fin}.csv",
        mime="text/csv",
        use_container_width=True
    )
with col_b2:
    st.info(f"El reporte incluye **{len(df_filtrado)} meses** de datos "
            f"({fecha_inicio.strftime('%b %Y')} – {fecha_fin.strftime('%b %Y')})")