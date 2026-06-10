import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Productos", page_icon="📦", layout="wide")
st.title("📦 Catálogo de Productos")

st.image("https://images.unsplash.com/photo-1607082348824-0a96f2a4b9da?w=800&h=200&fit=crop",
         caption="Catálogo de Productos", use_container_width=True)

@st.cache_data
def cargar_productos():
    return pd.DataFrame({
        "Nombre": ["Laptop Pro", "Mouse Inalámbrico", "Teclado Mecánico", "Monitor 24\"",
                   "Auriculares BT", "Webcam HD", "Disco SSD 1TB", "Hub USB-C"],
        "Categoría": ["Computadores", "Periféricos", "Periféricos", "Computadores",
                      "Audio", "Periféricos", "Almacenamiento", "Accesorios"],
        "Precio": [3500000, 85000, 220000, 950000, 310000, 180000, 420000, 95000],
        "Stock": [12, 45, 30, 8, 25, 18, 40, 60]
    })

df = cargar_productos()

st.divider()

# Filtro por categoría
categorias = st.multiselect(
    "🔍 Filtrar por categoría",
    options=df["Categoría"].unique(),
    default=df["Categoría"].unique()
)

df_filtrado = df[df["Categoría"].isin(categorias)] if categorias else df

# Tabla
st.subheader("📋 Listado de Productos")
st.dataframe(
    df_filtrado.style.format({"Precio": "${:,.0f}", "Stock": "{:,}"}),
    use_container_width=True
)
st.caption(f"Mostrando {len(df_filtrado)} de {len(df)} productos")

st.divider()

# Gráfico de barras
st.subheader("📊 Precio por Producto")
fig, ax = plt.subplots(figsize=(10, 5))
colores = ["steelblue" if s > 20 else "tomato" for s in df_filtrado["Stock"]]
bars = ax.bar(df_filtrado["Nombre"], df_filtrado["Precio"], color=colores)
ax.set_title("Precio por Producto (COP)", fontsize=14)
ax.set_ylabel("Precio (COP)")
ax.set_xlabel("Producto")
plt.xticks(rotation=30, ha="right")
for bar, precio in zip(bars, df_filtrado["Precio"]):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 20000,
            f"${precio:,.0f}", ha="center", fontsize=8)
ax.legend(handles=[
    plt.Rectangle((0,0),1,1, color="steelblue", label="Stock OK (>20)"),
    plt.Rectangle((0,0),1,1, color="tomato", label="Stock bajo (≤20)")
])
st.pyplot(fig)
plt.close(fig)

st.divider()

# Métricas
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("📦 Total Productos", len(df))
with col2:
    st.metric("💰 Precio Promedio", f"${df_filtrado['Precio'].mean():,.0f}")
with col3:
    st.metric("🏷️ Precio Más Alto", f"${df_filtrado['Precio'].max():,.0f}")