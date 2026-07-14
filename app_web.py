import streamlit as st
from groq import Groq
import sqlite3

# --- 1. CONFIGURACIÓN DE LA BASE DE DATOS (SQLite) ---

def init_db():
    """Crea el archivo de base de datos y la tabla si no existen."""
    conn = sqlite3.connect("historial_cv.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historial (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original TEXT,
            optimizado TEXT
        )
    """)
    conn.commit()
    conn.close()

def guardar_en_historial(original, optimizado):
    """Guarda un nuevo registro en la base de datos."""
    conn = sqlite3.connect("historial_cv.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO historial (original, optimizado) VALUES (?, ?)", 
        (original, optimizado)
    )
    conn.commit()
    conn.close()

def obtener_historial():
    """Recupera todos los registros ordenados del más nuevo al más antiguo."""
    conn = sqlite3.connect("historial_cv.db")
    cursor = conn.cursor()
    cursor.execute("SELECT original, optimizado FROM historial ORDER BY id DESC")
    filas = cursor.fetchall()
    conn.close()
    return filas

def borrar_todo_el_historial():
    """Limpia la tabla por completo."""
    conn = sqlite3.connect("historial_cv.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM historial")
    conn.commit()
    conn.close()

# Inicializamos la base de datos nada más arrancar la aplicación
init_db()


# --- 2. CONFIGURACIÓN DE LA INTERFAZ WEB (Streamlit) ---

st.set_page_config(page_title="IA CV Optimizer", page_icon="💼", layout="centered")

st.title("💼 Optimizador de CV con Historial Permanente")
st.write("Tus textos optimizados se guardarán de forma segura en tu base de datos local.")

# Entradas del usuario
api_key_usuario = st.text_input("Introduce tu API Key de Groq:", type="password")
habilidad = st.text_area(
    "¿Qué experiencia o habilidad quieres mejorar?",
    placeholder="Ejemplo: Atendí clientes y gestioné el inventario en un negocio familiar."
)

# Botón para activar el proceso
if st.button("🚀 Optimizar y Guardar"):
    if not api_key_usuario:
        st.warning("⚠️ Por favor, introduce tu API Key de Groq.")
    elif not habilidad.strip():
        st.warning("⚠️ Escribe alguna habilidad antes de optimizar.")
    else:
        with st.spinner("Procesando con la IA de Groq..."):
            try:
                client = Groq(api_key=api_key_usuario)
                answer = client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "Eres un experto en recursos humanos de élite. Tu tarea es "
                                "transformar la experiencia simple que te dé el usuario en 3 viñetas "
                                "(bullet points) profesionales, atractivas y orientadas a resultados. "
                                "Usa verbos de acción potentes y haz que suene muy profesional. "
                                "Devuelve SOLO las 3 viñetas, sin introducciones ni saludos."
                            )
                        },
                        {
                            "role": "user",
                            "content": habilidad
                        }
                    ]
                )
                
                # Extraemos el texto limpio
                resultado = answer.choices[0].message.content.strip()
                
                # Guardamos la idea original y el resultado en SQLite
                guardar_en_historial(habilidad, resultado)
                
                st.success("✨ ¡Listo! Se ha guardado en tu historial local.")
                st.text_area("Resultado generado:", value=resultado, height=150)
                
            except Exception as e:
                st.error(f"❌ Error de conexión: {e}")


# --- 3. SECCIÓN DEL HISTORIAL DE CONSULTAS ---

st.write("---")
st.header("📜 Tu Historial")

# Obtenemos la lista actualizada de la base de datos
datos_guardados = obtener_historial()

if not datos_guardados:
    st.info("Aún no tienes consultas guardadas. ¡Haz tu primera optimización arriba!")
else:
    # Botón para limpiar los datos si el usuario lo desea
    if st.button("🗑️ Borrar historial de la base de datos"):
        borrar_todo_el_historial()
        st.rerun()  # Recarga la web para actualizar la lista visualmente
    
    # Mostramos cada consulta guardada en un desplegable colapsable
    for original, optimizado in datos_guardados:
        # El título del desplegable será la idea original resumida
        with st.expander(f"📌 {original[:50]}..."):
            st.write("**Tu idea original:**")
            st.info(original)
            st.write("**Propuesta de la IA:**")
            # Usar st.code dibuja un cuadro gris con un botón para copiar el texto con un clic
            st.code(optimizado, language="markdown")