# NeumoVision — Radiografía CXR Demo

Pequeña plataforma didáctica para visualizar y practicar detección/localización en radiografías de tórax usando Streamlit.

## Estructura del repositorio
- app.py — Interfaz principal: canvas para anotaciones, validación de respuestas y casos clínicos.
- test_img.py — Ejemplo mínimo que carga y muestra una imagen con Streamlit.
- requirements.txt — Dependencias del proyecto.
- media/ — Imágenes de ejemplo usadas por la app.

## Objetivo
Proporcionar una herramienta ligera para que estudiantes o desarrolladores practiquen diagnóstico y localización en radiografías, con anotación manual y una validación básica de regiones.

## Requisitos
- macOS
- Python 3.10+ (recomendado)
- Streamlit y demás dependencias en requirements.txt

Instalación (macOS):
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Ejecutar
- Interfaz principal (anotación/validación):
```bash
streamlit run app.py
```
- Prueba rápida de imagen:
```bash
streamlit run test_img.py
```

## Notas técnicas
- app.py contiene utilidades como `calcular_iou` y la lista de casos (`CASOS_CLINICOS`). La validación actual es una aproximación simple; puede reemplazarse por un IoU completo si se requiere mayor precisión.
- Asegúrate de que las rutas en `CASOS_CLINICOS` apuntan a archivos existentes dentro de `media/` o a URLs accesibles.

## Contribuciones
- Añadir más casos clínicos a `CASOS_CLINICOS`.
- Mejorar la métrica de localización (IoU real).
- Añadir pruebas unitarias para la lógica de validación.

## Licencia
Proyecto de ejemplo — adaptar según necesidades.