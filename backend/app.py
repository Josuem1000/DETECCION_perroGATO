# from flask import Flask, request, jsonify
# from flask_cors import CORS
# import tensorflow as tf
# from tensorflow.keras.utils import load_img, img_to_array
# import numpy as np

# app = Flask(__name__)
# CORS(app)

# modelo = tf.keras.models.load_model(
#     'modelo_perros_gatos.h5'
# )

# @app.route('/predecir', methods=['POST'])
# def predecir():

#     archivo = request.files['imagen']

#     ruta = 'temp.jpg'
#     archivo.save(ruta)

#     img = load_img(ruta, target_size=(150,150))
#     img_array = img_to_array(img)

#     img_array = img_array / 255.0

#     img_array = np.expand_dims(
#         img_array,
#         axis=0
#     )

#     pred = modelo.predict(img_array)

#     resultado = (
#         "Perro"
#         if pred[0][0] > 0.5
#         else "Gato"
#     )

#     return jsonify({
#         "resultado": resultado
#     })

# app.run(debug=True)


from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from ultralytics import YOLO
import os
import traceback

# Inicializa la aplicación Flask
app = Flask(__name__)
# Permite solicitudes cross-origin desde el frontend
CORS(app)

# Cargar modelo YOLO pre-entrenado para detección de objetos
model = YOLO("yolov8n.pt")

# Clases COCO que nos interesan: dog y cat
CLASES_PERMITIDAS = {"dog": "Perro", "cat": "Gato"}

UPLOAD_FOLDER = "uploads"
RESULT_FOLDER = "results"

# Crear carpetas si no existen
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)

@app.route('/detectar', methods=['POST'])
def detectar():
    try:
        # Validar que el frontend envió un archivo
        if 'imagen' not in request.files:
            return jsonify({"error": "No se envió archivo de imagen"}), 400

        archivo = request.files['imagen']

        if archivo.filename == '':
            return jsonify({"error": "Archivo sin nombre"}), 400

        # Guardar la imagen enviada en la carpeta uploads
        ruta_imagen = os.path.join(UPLOAD_FOLDER, archivo.filename)
        archivo.save(ruta_imagen)

        # Ejecuta la detección YOLO sobre la imagen guardada
        # conf: umbral de confianza, iou: umbral para supresión de no máximos
        results = model(ruta_imagen, conf=0.25, iou=0.45)

        detecciones = []
        for r in results:
            # Extrae los cuadros detectados
            boxes = getattr(r, 'boxes', [])
            for box in boxes:
                clase_id = int(box.cls[0])
                clase_name = model.names.get(clase_id, '').lower()
                # Filtra solo perro y gato
                if clase_name in CLASES_PERMITIDAS:
                    confianza = float(box.conf[0])
                    detecciones.append({
                        "objeto": CLASES_PERMITIDAS[clase_name],
                        "confianza": round(confianza * 100, 2)
                    })

            # Guardar imagen con las detecciones marcadas en la carpeta results
            ruta_resultado = os.path.join(RESULT_FOLDER, archivo.filename)
            r.save(filename=ruta_resultado)

        if not detecciones:
            return jsonify({
                "imagen": archivo.filename,
                "detecciones": [],
                "mensaje": "No se detectaron perros ni gatos en la imagen. Usa una foto clara con el animal visible."
            })

        return jsonify({
            "imagen": archivo.filename,
            "detecciones": detecciones,
            "total": len(detecciones)
        })

    except Exception as e:
        print(f"Error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({"error": str(e)}), 500

# Endpoint que sirve la imagen procesada guardada en results/.
# El frontend carga esta URL para mostrar el resultado final.
@app.route('/results/<filename>')
def obtener_imagen(filename):
    try:
        return send_from_directory(RESULT_FOLDER, filename)
    except Exception as e:
        return jsonify({"error": str(e)}), 404

# Ejecuta la aplicación en localhost:5000
if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)