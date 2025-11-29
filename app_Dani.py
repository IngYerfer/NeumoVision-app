import streamlit as st
from ultralytics import YOLO
from PIL import Image

# ---------- CONFIG BÁSICA ----------
st.set_page_config(
    page_title="Plataforma de radiografías con YOLOv8",
    page_icon="🫁",
    layout="wide",
)

st.title("🫁 Visor de radiografías con YOLOv8")
st.write(
    "Sube una radiografía de tórax (o cualquier imagen por ahora) y el modelo intentará detectar hallazgos."
)

@st.cache_resource
def load_model():
    # Por ahora usamos un modelo demo de YOLOv8 (pre-entrenado)
    # Más adelante cambiamos esto por tu modelo entrenado: YOLO('models/yolov8_cxr.pt')
    model = YOLO("yolov8n.pt")  # se descarga automáticamente la primera vez
    return model

model = load_model()

# ---------- SUBIR IMAGEN ----------
uploaded_file = st.file_uploader(
    "Sube una imagen (PNG/JPG)", type=["png", "jpg", "jpeg"]
)

if uploaded_file is not None:
    # Cargar imagen
    image = Image.open(uploaded_file).convert("RGB")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📷 Imagen original")
        st.image(image, use_container_width=True)

    # ---------- PREDICCIÓN ----------
    st.markdown("---")
    st.markdown("### 🧠 Ejecutando YOLOv8...")

    results = model.predict(image, conf=0.25)

    # Imagen con las cajas
    result_image = results[0].plot()  # numpy array BGR

    # Convertir a RGB para mostrar
    result_image_rgb = result_image[..., ::-1]

    with col2:
        st.markdown("### 🔍 Detecciones")
        st.image(result_image_rgb, use_container_width=True)

    # Mostrar etiquetas detectadas
    st.markdown("### 📋 Hallazgos detectados")
    boxes = results[0].boxes
    names = results[0].names

    if boxes is not None and len(boxes) > 0:
        for box in boxes:
            cls_id = int(box.cls[0])
            label = names[cls_id]
            conf = float(box.conf[0])
            st.write(f"- **{label}** (confianza: {conf:.2f})")
    else:
        st.info("No se detectaron objetos con el umbral de confianza actual.")
else:
    st.info("Sube una imagen para comenzar.")