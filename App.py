import os
import pandas as pd
import streamlit as st
from fpdf import FPDF
from datetime import datetime
import sqlite3
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
import sys

# ==========================================
# CONFIGURACIÓN Y RUTAS (RUTAS RELATIVAS)
# ==========================================
# Esta ruta asume que tienes una carpeta llamada "Datasets" en el mismo lugar que este script.
# Dentro de "Datasets" debe haber otra llamada "Dataset ampliado mundialmente".
RUTA_BASE = os.path.join("Datasets", "Dataset ampliado mundialmente")
ARCHIVOS = ["arabica_data_cleaned.csv", "robusta_data_cleaned.csv", "merged_data_cleaned.csv"]

# ==========================================
# FUNCIONES DE BASE DE DATOS Y CORREO
# ==========================================
def conectar_db():
    conn = sqlite3.connect('coffeecore_registro.db')
    cursor = conn.cursor()
    
    # Creamos la tabla con las nuevas columnas necesarias
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS registros_ia (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT,
            email TEXT,
            empresa TEXT,
            pais TEXT,
            perfil TEXT,
            puntaje_ia REAL,
            datos_tecnicos TEXT,
            fecha TEXT
        )
    ''')
    conn.commit()
    return conn

def enviar_correo(destinatario, nombre_archivo, contenido_pdf):
    # ATENCIÓN: Necesitas una contraseña de aplicación de Gmail para esto.
    remitente = "tu_correo@gmail.com" 
    password = "tu_password_de_aplicacion" 
    
    msg = MIMEMultipart()
    msg['From'] = remitente
    msg['To'] = destinatario
    msg['Subject'] = f"Reporte Avanzado CoffeeCore - {datetime.now().strftime('%d/%m/%Y')}"
    
    cuerpo = "Se adjunta el análisis técnico y comparativo de su muestra de café."
    msg.attach(MIMEText(cuerpo, 'plain'))
    
    part = MIMEApplication(contenido_pdf, Name=nombre_archivo)
    part['Content-Disposition'] = f'attachment; filename="{nombre_archivo}"'
    msg.attach(part)
    
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(remitente, password)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        st.error(f"Error al enviar correo: {e}")
        return False

# ==========================================
# CARGA DE DATOS
# ==========================================
@st.cache_data
def cargar_datos_maestros():
    dfs = []
    for f in ARCHIVOS:
        ruta = os.path.join(RUTA_BASE, f)
        if os.path.exists(ruta):
            df_t = pd.read_csv(ruta)
            df_t.columns = [c.replace(" ", ".") for c in df_t.columns]
            df_t['Verificacion'] = f"https://database.coffeeinstitute.org/coffee/view/{df_t.index}"
            df_t['Fuente'] = f
            dfs.append(df_t)
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()

# ==========================================
# APLICACIÓN PRINCIPAL
# ==========================================
def main():
    st.set_page_config(page_title="CoffeeCore PRO v4", layout="wide")
    df_global = cargar_datos_maestros()
    
    if "autenticado" not in st.session_state:
        st.session_state.autenticado = False

    if not st.session_state.autenticado:
        with st.form("registro"):
            st.title("☕ Registro CoffeeCore")
            nombre = st.text_input("Nombre completo *")
            correo = st.text_input("Correo electrónico *")
            empresa = st.text_input("Empresa")
            
            paises_unicos = df_global['Country.of.Origin'].dropna().astype(str).unique().tolist() if not df_global.empty else ["Desconocido"]
            pais = st.selectbox("País", sorted(paises_unicos))
            rol = st.selectbox("Acceso", ["Usuario", "Administrador"])
            
            if st.form_submit_button("Ingresar"):
                if nombre and correo:
                    st.session_state.autenticado = True
                    st.session_state.user_data = {
                        "nombre": nombre, "email": correo, "empresa": empresa, 
                        "pais": pais, "rol": rol, "fecha": datetime.now().strftime("%Y-%m-%d")
                    }
                    st.rerun()
        st.stop()

    u = st.session_state.user_data
    st.sidebar.success(f"Conectado: {u['nombre']}")
    
    if u['rol'] == "Administrador":
        st.header("🕵️ Panel de Auditoría")
        conn = conectar_db()
        logs = pd.read_sql_query("SELECT * FROM registros_ia", conn)
        st.dataframe(logs)
        conn.close()
    else:
        st.header(f"Panel de Evaluación Técnica - {u['pais']}")
        
        with st.form("formulario_evaluacion"):
            st.subheader("🌾 Datos de Cultivo y Procesamiento")
            col_agri1, col_agri2, col_agri3 = st.columns(3)
            
            with col_agri1:
                st.markdown("**Datos Comunes**")
                variedad = st.text_input("Variedad", "Bourbon / Pacas")
                metodo_proceso = st.selectbox("Método de Procesamiento", ["Lavado", "Natural", "Honey", "Anaeróbico"])
                altitud = st.number_input("Altitud (msnm)", 0, 3000, 1300)
                humedad = st.slider("Humedad del grano (%)", 0.0, 20.0, 11.5)

            with col_agri2:
                st.markdown("**Parámetros Técnicos**")
                densidad = st.number_input("Densidad (g/L)", 0, 1000, 700)
                color = st.selectbox("Color del grano", ["Verde", "Azulado", "Amarillento", "Blanquecino"])
                defectos_primarios = st.number_input("Defectos Primarios", 0, 50, 0)
                defectos_secundarios = st.number_input("Defectos Secundarios", 0, 100, 2)

            with col_agri3:
                st.markdown("**Datos Especializados**")
                precipitacion = st.number_input("Precipitación anual (mm)", 0, 5000, 1500)
                tipo_suelo = st.text_input("Tipo de Suelo", "Volcánico")
                exposicion_solar = st.slider("Sombra (%)", 0, 100, 40)
                fertilizacion = st.text_input("Plan Fertilizante", "Orgánico")

            st.divider()

            activar_catacion = st.checkbox("🧪 Activar Ficha de Catación (Evaluación Sensorial)")
            catacion_datos = {}
            if activar_catacion:
                col_cat1, col_cat2 = st.columns(2)
                with col_cat1:
                    catacion_datos['aroma'] = st.slider("Aroma/Fragancia", 6.0, 10.0, 7.5)
                    catacion_datos['sabor'] = st.slider("Sabor", 6.0, 10.0, 7.5)
                    catacion_datos['acidez'] = st.slider("Acidez", 6.0, 10.0, 7.5)
                with col_cat2:
                    catacion_datos['cuerpo'] = st.slider("Cuerpo", 6.0, 10.0, 7.5)
                    catacion_datos['balance'] = st.slider("Balance", 6.0, 10.0, 7.5)
                    catacion_datos['limpieza'] = st.slider("Limpieza (Clean Cup)", 6.0, 10.0, 10.0)

            submit_evaluacion = st.form_submit_button("🚀 Evaluar Muestra y Generar Reporte")

        if submit_evaluacion:
            stats_pais = df_global[df_global['Country.of.Origin'] == u['pais']]
            promedio_pais = stats_pais['Total.Cup.Points'].mean() if not stats_pais.empty else 82.0
            
            if activar_catacion:
                puntaje_ia = sum(catacion_datos.values()) / len(catacion_datos) * 10
            else:
                puntaje_ia = 80.0 + (altitud/1000) - (defectos_primarios * 0.5)

            # Guardar en DB
            resumen_tecnico = f"Var: {variedad}, Proc: {metodo_proceso}, Def: {defectos_primarios}P/{defectos_secundarios}S"
            conn = conectar_db()
            conn.execute("INSERT INTO registros_ia (usuario, email, empresa, pais, perfil, puntaje_ia, datos_tecnicos, fecha) VALUES (?,?,?,?,?,?,?,?)",
                         (u['nombre'], u['email'], u['empresa'], u['pais'], "Usuario", puntaje_ia, resumen_tecnico, u['fecha']))
            conn.commit()
            conn.close()

            # --- GENERACIÓN DE PDF ---
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", 'B', 16)
            pdf.cell(0, 10, f"REPORTE COFFEECORE PRO - {u['empresa']}", ln=True, align='C')
            pdf.set_font("Arial", size=11)
            pdf.ln(10)
            pdf.cell(0, 7, f"Productor: {u['nombre']} | Pais: {u['pais']} | Email: {u['email']}", ln=True)
            
            pdf.ln(5)
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(0, 10, "1. PERFIL DE CULTIVO", ln=True)
            pdf.set_font("Arial", size=10)
            pdf.cell(0, 7, f"- Variedad: {variedad} | Altitud: {altitud} msnm | Proceso: {metodo_proceso}", ln=True)
            pdf.cell(0, 7, f"- Humedad: {humedad}% | Defectos: {defectos_primarios}P / {defectos_secundarios}S", ln=True)
            
            pdf.ln(5)
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(0, 10, "2. RESULTADO COMPARATIVO IA", ln=True)
            pdf.cell(0, 7, f"- Puntaje Obtenido: {puntaje_ia:.2f} pts", ln=True)
            pdf.cell(0, 7, f"- Promedio en {u['pais']}: {promedio_pais:.2f} pts", ln=True)

            pdf_bytes = pdf.output(dest='S').encode('latin-1')

            # Entrega doble
            enviar_correo(u['email'], f"Reporte_{u['nombre']}.pdf", pdf_bytes)
            st.success("¡Análisis completado! Reporte enviado al correo y disponible para descarga.")
            st.download_button("📥 Descargar Reporte (PDF)", pdf_bytes, f"Reporte_{u['nombre']}.pdf", "application/pdf")
            st.balloons()

        st.subheader("🔍 Verificación de Autenticidad")
        df_p = df_global[df_global['Country.of.Origin'] == u['pais']].head(10)
        st.dataframe(df_p[['Farm.Name', 'Variety', 'Total.Cup.Points', 'Verificacion']])

# ==========================================
# EJECUCIÓN DIRECTA (VÁLIDO PARA VS CODE Y NUBE)
# ==========================================
if __name__ == "__main__":
    if st.runtime.exists(): main()
    else:
        from streamlit.web import cli as stcli
        sys.argv = ["streamlit", "run", sys.argv[0]]
        sys.exit(stcli.main())