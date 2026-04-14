# =========================================================
# ☕ SISTEMA COMPLETO DE CALIDAD DE CAFÉ
# ML + AGRONOMÍA + ANÁLISIS
# =========================================================
import os
import sys
import streamlit.web.cli as stcli

import os
import sys
import streamlit.web.cli as stcli

def resolver_boton_play():
    # Si el archivo se ejecuta directamente (botón Play)
    if __name__ == "__main__":
        # Evitamos un bucle infinito con una variable de entorno
        if not os.environ.get("STREAMLIT_RUN_ONCE"):
            os.environ["STREAMLIT_RUN_ONCE"] = "true"
            # Reconfiguramos los argumentos para que Python crea que escribiste 'streamlit run...'
            sys.argv = ["streamlit", "run", sys.argv[0]]
            # Ejecutamos el motor de Streamlit y cerramos el proceso normal
            sys.exit(stcli.main())

resolver_boton_play()

#Eliminar el bloque de arriba(permite que el funcion de play de VScode,funcione con este codigo.)

import pandas as pd
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression

# =========================================================
# CONFIG APP
# =========================================================

st.title("☕ Sistema Inteligente de Café PRO")
st.write("Predicción con Machine Learning + Evaluación Agronómica")

# =========================================================
# CARGA DE DATASET
# =========================================================

# =========================================================
# CARGA DE DATASET
# =========================================================

ruta_archivo = r"C:\Users\Victo\OneDrive\Escritorio\Trabajos en python\Hackaton\Codigo modificado\Datasets\Dataset Joseph.csv"
df = pd.read_csv(ruta_archivo)

st.subheader("📊 Dataset")
st.dataframe(df)



# =========================================================
# MODELO ML
# =========================================================

features = [
    "Aroma", "Flavor", "Aftertaste", "Acidity", "Body",
    "Balance", "Overall", "Moisture Percentage",
    "Category One Defects", "Category Two Defects", "Altitude"
]

X = df[features]
y = df["Total Cup Points"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = LinearRegression()
model.fit(X_train, y_train)

# =========================================================
# FUNCIÓN AGRONÓMICA (REAL)
# =========================================================

def calcular_calidad(altura, temperatura, humedad, sol):

    calidad_altura = max(0, 4 - ((altura - 1500) ** 2) / 300000)
    calidad_temp = max(0, 3 - ((temperatura - 22) ** 2) / 20)
    calidad_hum = (humedad - 50) / 40 * 1.5
    calidad_sol = max(0, 1.5 - ((sol - 7) ** 2) / 10)

    calidad = calidad_altura + calidad_temp + calidad_hum + calidad_sol

    return round(max(0, min(10, calidad)), 1)

# =========================================================
# ANÁLISIS
# =========================================================

def analizar(altura, temp, hum, sol):

    mensajes = []

    if altura < 1200:
        mensajes.append("Altura baja → menor desarrollo del grano")
    elif altura > 1800:
        mensajes.append("Altura muy alta → crecimiento más lento")
    else:
        mensajes.append("Altura óptima")

    if temp > 25:
        mensajes.append("Temperatura alta → afecta calidad")
    elif temp < 18:
        mensajes.append("Temperatura baja → desarrollo lento")
    else:
        mensajes.append("Temperatura ideal")

    if hum < 60:
        mensajes.append("Baja humedad → estrés hídrico")
    elif hum > 80:
        mensajes.append("Exceso de humedad → riesgo de hongos")
    else:
        mensajes.append("Humedad adecuada")

    if sol < 5:
        mensajes.append("Poco sol → maduración lenta")
    elif sol > 9:
        mensajes.append("Exceso de sol → estrés térmico")
    else:
        mensajes.append("Sol adecuado")

    return mensajes

# =========================================================
# RECOMENDACIONES
# =========================================================

def recomendar(altura, temp, hum, sol):

    rec = []

    if temp > 25:
        rec.append("Agregar sombra (árboles)")
    if hum < 60:
        rec.append("Aumentar riego")
    if sol > 9:
        rec.append("Reducir exposición solar")
    if altura < 1000:
        rec.append("Cultivar en mayor altitud")

    return rec if rec else ["Condiciones óptimas"]

# =========================================================
# INPUTS
# =========================================================

st.subheader("🧪 Datos sensoriales (ML)")

aroma = st.slider("Aroma", 5.0, 10.0, 8.0)
flavor = st.slider("Flavor", 5.0, 10.0, 8.0)
aftertaste = st.slider("Aftertaste", 5.0, 10.0, 8.0)
acidity = st.slider("Acidity", 5.0, 10.0, 8.0)
body = st.slider("Body", 5.0, 10.0, 8.0)
balance = st.slider("Balance", 5.0, 10.0, 8.0)
overall = st.slider("Overall", 5.0, 10.0, 8.0)
moisture = st.slider("Moisture Percentage", 8.0, 13.0, 11.0)
defect1 = st.slider("Category One Defects", 0, 10, 0)
defect2 = st.slider("Category Two Defects", 0, 20, 2)
altitude = st.slider("Altitude", 800, 2200, 1500)

st.subheader("🌱 Condiciones reales")

temp = st.slider("Temperatura (°C)", 10, 35, 22)
hum = st.slider("Humedad (%)", 40, 90, 70)
sol = st.slider("Horas de sol", 3, 12, 7)

# =========================================================
# BOTÓN PRINCIPAL
# =========================================================

if st.button("🚀 Evaluar Café"):

    # ===== ML =====
    nuevo = pd.DataFrame({
        "Aroma": [aroma],
        "Flavor": [flavor],
        "Aftertaste": [aftertaste],
        "Acidity": [acidity],
        "Body": [body],
        "Balance": [balance],
        "Overall": [overall],
        "Moisture Percentage": [moisture],
        "Category One Defects": [defect1],
        "Category Two Defects": [defect2],
        "Altitude": [altitude]
    })

    pred = model.predict(nuevo)[0]

    # ===== AGRONÓMICO =====
    calidad_real = calcular_calidad(altitude, temp, hum, sol)
    analisis = analizar(altitude, temp, hum, sol)
    recomendaciones = recomendar(altitude, temp, hum, sol)

    # =========================================================
    # RESULTADOS
    # =========================================================

    st.subheader("📊 Resultados")

    st.success(f"☕ ML Score: {pred:.2f}")
    st.info(f"🌱 Calidad Real: {calidad_real}/10")

    st.subheader("🧠 Análisis")
    for a in analisis:
        st.write("•", a)

    st.subheader("🛠️ Recomendaciones")
    for r in recomendaciones:
        st.write("•", r)

    # =========================================================
    # GRÁFICA
    # =========================================================

    x = list(range(600, 2000, 50))
    y = [calcular_calidad(i, 22, 70, 7) for i in x]

    fig, ax = plt.subplots()
    ax.plot(x, y)
    ax.set_title("Altura vs Calidad")
    ax.set_xlabel("Altura")
    ax.set_ylabel("Calidad")

    st.pyplot(fig)