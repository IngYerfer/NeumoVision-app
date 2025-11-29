import streamlit as st
import pandas as pd
from PIL import Image
from streamlit_drawable_canvas import st_canvas
import requests
from io import BytesIO
import numpy as np  # <--- ASEGÚRATE DE QUE ESTA LÍNEA ESTÉ AQUÍ

"""NeumoVision - Plataforma de Entrenamiento Radiológico Interactivo
Esta aplicación web permite a los usuarios entrenar sus habilidades en la interpretación de radiografías de tórax.
Los usuarios pueden revisar casos clínicos, marcar áreas de interés en las imágenes y recibir retroalimentación inmediata.
"""

"""--- IMPORTANTE ---
Para ejecutar esta aplicación, asegúrate de tener instaladas las siguientes librerías:
- streamlit
- pandas
- pillow
- streamlit-drawable-canvas
- requests
Puedes instalarlas usando pip:
pip install streamlit pandas pillow streamlit-drawable-canvas requests
Luego, ejecuta la aplicación con:
streamlit run app.py
--- FIN IMPORTANTE ---"""

"""--- NOTAS ---
1. Esta es una versión simplificada para propósitos educativos. En un entorno de producción, las imágenes y datos clínicos deberían provenir de una base de datos segura y cumplir con las normativas de privacidad.
2. La validación de las áreas marcadas es básica y debería mejorarse para casos reales.
3. Asegúrate de tener las imágenes en la carpeta 'media' o ajusta las rutas según sea necesario.
--- FIN NOTAS ---"""

"""---SALUDOS---
Desarrollado por el equipo de NeumoVision. ¡Gracias por usar nuestra plataforma para mejorar tus habilidades radiológicas!
---FIN SALUDOS---"""

""" Mensaje personal 
Te amo Daniela. Gracias por tu apoyo incondicional en este proyecto.
"""

"""___ INICIO DE LA APLICACIÓN ___"""

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(
    page_title="NeumoVision - Entrenamiento Radiológico",
    page_icon="🫁",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- ESTILOS CSS PERSONALIZADOS (MODO OSCURO CLÍNICO) ---
st.markdown("""
    <style>
    .stApp {
        background-color: #0E1117;
    }
    .css-1aumxhk {
        background-color: #262730;
        color: white;
    }
    h1, h2, h3 {
        color: #E0E0E0;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

# --- DATOS MOCK (SIMULACIÓN DE BASE DE DATOS) ---
# En producción, esto vendría de una DB real.
# Usamos URLs de imágenes de dominio público (Wikimedia/NIH).
CASOS_CLINICOS = [
    {
        "id": 1,
        "historia": "Paciente masculino de 65 años, fumador crónico. Presenta tos persistente y pérdida de peso.",
        #"url_imagen": "https://upload.wikimedia.org/wikipedia/commons/b/bf/Thorax_pa_peripheres_Bronchialcarcinom_li_OF_markiert.jpg", 
        "url_imagen": "media/thorax.jpg", 
        "diagnostico_correcto": "Nódulo Pulmonar",
        "roi_correcto": {"x": 450, "y": 200, "w": 100, "h": 100}, # Coordenadas aproximadas de la lesión (Ground Truth)
        "dificultad": "Intermedio"
    },
    {
        "id": 2,
        "historia": "Paciente femenino de 30 años, dolor torácico pleurítico y disnea súbita.",
        #"url_imagen": "https://upload.wikimedia.org/wikipedia/commons/2/2f/Pneumothorax_CXR.jpg", # Nota: Usando imagen genérica para el ejemplo
        "url_imagen": "media/Pneumothorax_CXR.jpg", 
        "diagnostico_correcto": "Neumotórax",
        "roi_correcto": {"x": 100, "y": 100, "w": 200, "h": 300},
        "dificultad": "Avanzado"
    }
]

OPCIONES_DIAGNOSTICO = ["Normal", "Neumonía", "Nódulo Pulmonar", "Neumotórax", "Derrame Pleural", "Cardiomegalia"]

# --- FUNCIONES AUXILIARES ---

@st.cache_data
def cargar_imagen(url):
    try:
        #response = requests.get(url)
        #img = Image.open(BytesIO(response.content)).convert("RGB")
        image = Image.open(url).convert("RGB")
        #image = Image.open("media/thorax.jpg").convert("RGB")
        #img = Image.open(response.content).convert("RGB")
        return image
    except:
        return None

def calcular_iou(boxA, boxB):
    # Simulación simple de Intersection over Union (IoU) para validar la zona marcada
    # box = [x, y, w, h]
    # Esta es una validación simplificada para el demo:
    # Verificamos si el centro de la caja del usuario está dentro de la caja correcta
    center_x = boxA['left'] + boxA['width'] / 2
    center_y = boxA['top'] + boxA['height'] / 2
    
    #print(  f"User Box: x={boxA['left']}, y={boxA['top']}, w={boxA['width']}, h={boxA['height']}"  )
    #print(  f"Center User Box: ({center_x}, {center_y})"  )
    #print(  f"GT Box: x={boxB['x']}, y={boxB['y']}, w={boxB['w']}, h={boxB['h']}"  )
    
    x_in = boxB['x'] < center_x < boxB['x'] + boxB['w']
    y_in = boxB['y'] < center_y < boxB['y'] + boxB['h']
    
    return x_in and y_in

# --- LÓGICA DE ESTADO (SESSION STATE) ---
if 'indice_caso' not in st.session_state:
    st.session_state.indice_caso = 0
if 'puntaje' not in st.session_state:
    st.session_state.puntaje = 0
if 'feedback_mostrado' not in st.session_state:
    st.session_state.feedback_mostrado = False

# --- UI PRINCIPAL ---

# Sidebar
with st.sidebar:
    st.title("🫁 NeumoVision")
    st.markdown("---")
    st.metric(label="Puntaje de Precisión", value=f"{st.session_state.puntaje} XP")
    st.progress(st.session_state.indice_caso / len(CASOS_CLINICOS))
    st.write(f"**Caso {st.session_state.indice_caso + 1} de {len(CASOS_CLINICOS)}**")
    
    st.info("💡 **Tip:** Usa el botón izquierdo del mouse para dibujar un rectángulo sobre la patología.")
    
    if st.button("Reiniciar Sesión"):
        st.session_state.indice_caso = 0
        st.session_state.puntaje = 0
        st.session_state.feedback_mostrado = False
        st.rerun()

# Área Principal
if st.session_state.indice_caso < len(CASOS_CLINICOS):
    caso_actual = CASOS_CLINICOS[st.session_state.indice_caso]
    
    st.subheader(f"Historia Clínica (Dificultad: {caso_actual['dificultad']})")
    st.write(caso_actual['historia'])
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Cargar imagen y convertir explícitamente a RGB
        bg_image = cargar_imagen(caso_actual['url_imagen'])
        
        if bg_image:
            # Asegurar que sea RGB (esto evita problemas con ciertos formatos de imagen)
            if bg_image.mode != "RGB":
                bg_image = bg_image.convert("RGB")

            # Configuración del Canvas (VOLVEMOS A PASAR bg_image, NO EL ARRAY)
            canvas_result = st_canvas(
                fill_color="rgba(255, 165, 0, 0.3)",
                stroke_width=3,
                stroke_color="#FFA500",
                background_image=bg_image,  # <--- AQUÍ DEBE IR EL OBJETO PIL
                update_streamlit=True,
                height=500, 
                drawing_mode="rect",
                key=f"canvas_{st.session_state.indice_caso}",
                display_toolbar=True
            )
        else:
            st.error("Error cargando la imagen radiológica.")
            

    with col2:
        st.markdown("### Diagnóstico")
        diagnostico_usuario = st.selectbox("¿Cuál es la patología principal?", OPCIONES_DIAGNOSTICO)
        
        submit_btn = st.button("Validar Diagnóstico", type="primary")

        # LÓGICA DE VALIDACIÓN
        if submit_btn:
            if canvas_result.json_data is not None and len(canvas_result.json_data["objects"]) > 0:
                # Obtener el último dibujo del usuario
                user_box = canvas_result.json_data["objects"][-1] 
                gt_box = caso_actual['roi_correcto']
                
                # 1. Validar Zona (Geometría)
                zona_correcta = calcular_iou(user_box, gt_box)
                
                # 2. Validar Etiqueta (Texto)
                etiqueta_correcta = diagnostico_usuario == caso_actual['diagnostico_correcto']
                
                st.session_state.feedback_mostrado = True
                
                if zona_correcta and etiqueta_correcta:
                    st.success("✅ ¡Excelente! Diagnóstico y localización correctos.")
                    st.balloons()
                    st.session_state.puntaje += 100
                elif etiqueta_correcta and not zona_correcta:
                    st.warning("⚠️ Diagnóstico correcto, pero la localización no es precisa. Revisa la anatomía.")
                    st.session_state.puntaje += 50
                elif not etiqueta_correcta and zona_correcta:
                    st.warning(f"⚠️ Localizaste bien la lesión, pero el diagnóstico es incorrecto. Era: {caso_actual['diagnostico_correcto']}.")
                else:
                    st.error(f"❌ Incorrecto. Se trataba de un {caso_actual['diagnostico_correcto']}.")
                
            else:
                st.warning("⚠️ Por favor, marca la zona de la patología en la imagen antes de enviar.")

        # Botón para siguiente caso
        if st.session_state.feedback_mostrado:
            if st.button("Siguiente Caso ➡️"):
                st.session_state.indice_caso += 1
                st.session_state.feedback_mostrado = False
                st.rerun()

else:
    # Pantalla final
    st.title("🎉 ¡Entrenamiento Completado!")
    st.write(f"Tu puntaje final es: **{st.session_state.puntaje} XP**")
    if st.session_state.puntaje > 100:
        st.success("Nivel alcanzado: **Residente Senior**")
    else:
        st.info("Nivel alcanzado: **Estudiante de Medicina**")
    st.button("Reiniciar Entrenamiento", on_click=lambda: [st.session_state.update({'indice_caso': 0, 'puntaje': 0})])