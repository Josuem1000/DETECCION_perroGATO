<template>
  <!-- Página principal del detector -->
  <q-page class="page-background flex flex-center">
    <div class="content-shell">
      <q-card flat bordered class="app-card">
          <q-card-section class="card-header">
            <div>
              <!-- Título de la aplicación -->
              <div class="page-title">Detector de objetos</div>
              <div class="page-subtitle">
                Sube una foto y obtén detecciones precisas de perros y gatos con una vista cómoda y profesional.
              </div>
            </div>
            <!-- Etiqueta que indica el motor de detección -->
            <q-chip color="secondary" text-color="white" outline label="YOLO" class="chip" />
          </q-card-section>

          <q-separator />

          <q-card-section class="card-body">
            <div class="upload-panel q-pa-lg">
              <div class="upload-icon">
                <q-icon name="image" size="48px" />
              </div>
              <div class="upload-title">Selecciona una imagen</div>
              <div class="upload-helper">Formatos: JPG, PNG, GIF. Tamaño máximo 10 MB.</div>

              <!-- Botón para abrir el selector de archivos del navegador -->
              <label for="fileInput" class="upload-button q-mt-md">
                <q-icon name="upload" size="18px" class="upload-button-icon" />
                <span>Elegir archivo</span>
              </label>
              <!-- Input oculto que recibe la imagen seleccionada -->
              <input
                id="fileInput"
                type="file"
                accept="image/*"
                class="hidden-input"
                @change="seleccionarImagen"
              />

              <!-- Nombre del archivo seleccionado -->
              <div v-if="imagen" class="selected-file q-mt-sm">
                Archivo: <strong>{{ imagen.name }}</strong>
              </div>

              <!-- Vista previa local de la imagen antes de enviar -->
              <div v-if="imagenPreview" class="preview-card q-mt-md">
                <img :src="imagenPreview" alt="Vista previa" class="preview-image" />
              </div>
            </div>

            <!-- Botón que envía la imagen al backend -->
            <q-btn
              unelevated
              color="secondary"
              label="Detectar ahora"
              class="q-mt-lg full-width-btn"
              @click="enviarImagen"
              :disable="!imagen || cargando"
              :loading="cargando"
            />
          </q-card-section>

          <q-separator />

          <q-card-section class="result-section" v-if="imagenResultado || mensaje">
            <div class="result-title">Resultado de la detección</div>
            <div class="result-container">
              <!-- Imagen procesada retornada por el backend -->
              <img v-if="imagenResultado" :src="imagenResultado" alt="Resultado de detección" class="result-image" />
              <!-- Mensaje de estado o error -->
              <div v-if="mensaje" class="info-message q-mt-md">{{ mensaje }}</div>
              <!-- Lista de objetos detectados -->
              <div v-if="detecciones.length" class="deteccion-list q-mt-md">
                <div class="deteccion-item" v-for="(item, index) in detecciones" :key="index">
                  <span class="deteccion-objecto">{{ item.objeto }}</span>
                </div>
              </div>
            </div>
          </q-card-section>

        </q-card>
    </div>
  </q-page>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'

// Variables reactivas para manejar el estado de la aplicación
// imagen: archivo seleccionado por el usuario
// imagenPreview: URL local para mostrar la previsualización
// imagenResultado: URL de la imagen procesada devuelta por el backend
// detecciones: lista de objetos detectados (perro/gato)
// mensaje: texto informativo o de error
// cargando: estado de carga del botón
const imagen = ref(null)
const imagenPreview = ref('')
const imagenResultado = ref('')
const detecciones = ref([])
const mensaje = ref('')
const cargando = ref(false)
let previewUrl = ''

// Función que se ejecuta cuando el usuario elige un archivo
// Guarda el archivo en `imagen`, genera una vista previa y limpia resultados previos
const seleccionarImagen = (e) => {
  const file = e.target.files[0]
  if (!file) {
    return
  }

  imagen.value = file
  if (previewUrl) {
    URL.revokeObjectURL(previewUrl)
  }
  previewUrl = URL.createObjectURL(file)
  imagenPreview.value = previewUrl
  imagenResultado.value = ''
  detecciones.value = []
  mensaje.value = ''
}

// Función que envía la imagen al backend y recibe la respuesta de detección
const enviarImagen = async () => {
  if (!imagen.value) {
    return
  }

  cargando.value = true
  const formData = new FormData()
  formData.append('imagen', imagen.value)

  try {
    const res = await axios.post('http://127.0.0.1:5000/detectar', formData)

    // Guardar URL para mostrar la imagen procesada
    imagenResultado.value = res.data.imagen ? 'http://127.0.0.1:5000/results/' + res.data.imagen : ''

    // Guardar datos recibidos del backend
    detecciones.value = res.data.detecciones || []
    mensaje.value = res.data.mensaje || (detecciones.value.length ? `Se detectaron ${detecciones.value.length} objetos.` : 'No se detectaron perros ni gatos.')
  } catch (error) {
    console.error('Error al detectar:', error)
    mensaje.value = error.response?.data?.error || error.message || 'Error al conectar con el backend'
    imagenResultado.value = ''
    detecciones.value = []
  } finally {
    cargando.value = false
  }
}
</script>

<style scoped>
.page-background {
  min-height: 100vh;
  padding: 48px 24px;
  background: radial-gradient(circle at top left, rgba(59, 130, 246, 0.16), transparent 30%),
    linear-gradient(180deg, #f4f8ff 0%, #eef4fb 52%, #fefefe 100%);
}

.content-shell {
  width: min(1120px, 100%);
}

.app-card {
  border-radius: 28px;
  border: 1px solid rgba(59, 130, 246, 0.12);
  box-shadow: 0 28px 80px rgba(15, 23, 42, 0.08);
  overflow: hidden;
  background: rgba(255, 255, 255, 0.98);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  padding: 32px 32px 24px;
}

.page-title {
  font-size: 1.75rem;
  font-weight: 700;
  color: #0f172a;
}

.page-subtitle {
  margin-top: 10px;
  max-width: 520px;
  color: #475569;
  font-size: 1rem;
  line-height: 1.7;
}

.chip {
  padding: 8px 14px;
  font-weight: 600;
}

.card-body {
  padding: 28px 32px 32px;
}

.upload-panel {
  display: grid;
  gap: 16px;
  text-align: center;
  padding: 36px 28px;
  border-radius: 22px;
  border: 1px dashed rgba(59, 130, 246, 0.18);
  background: rgba(235, 245, 255, 0.92);
}

.upload-icon {
  display: grid;
  place-items: center;
  width: 92px;
  height: 92px;
  margin: 0 auto;
  border-radius: 50%;
  background: rgba(59, 130, 246, 0.12);
  color: #2563eb;
}

.upload-title {
  font-size: 1.15rem;
  font-weight: 700;
  color: #0f172a;
}

.upload-helper {
  color: #64748b;
  font-size: 0.97rem;
}

.upload-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 14px 22px;
  border-radius: 999px;
  background: #2563eb;
  color: #ffffff;
  font-weight: 700;
  cursor: pointer;
  transition: transform 0.2s ease, background 0.2s ease;
}

.upload-button:hover {
  transform: translateY(-1px);
  background: #1d4ed8;
}

.upload-button-icon {
  color: #ffffff;
}

.hidden-input {
  display: none;
}

.selected-file {
  color: #0f172a;
  font-size: 0.95rem;
}

.selected-file strong {
  color: #2563eb;
}

.preview-card {
  border-radius: 20px;
  overflow: hidden;
  border: 1px solid rgba(59, 130, 246, 0.14);
  background: #ffffff;
}

.preview-image {
  width: 100%;
  height: auto;
  display: block;
}

.full-width-btn {
  width: 100%;
}

.result-section {
  padding: 28px 32px 32px;
  background: rgba(239, 246, 255, 0.9);
}

.result-title {
  font-size: 1.05rem;
  font-weight: 700;
  color: #0f172a;
  margin-bottom: 18px;
}

.result-container {
  display: grid;
  justify-items: center;
  padding: 24px;
  border-radius: 22px;
  background: #ffffff;
  border: 1px solid rgba(59, 130, 246, 0.14);
}

.result-image {
  width: 100%;
  max-width: 760px;
  border-radius: 18px;
  object-fit: contain;
}

.info-message {
  padding: 18px 20px;
  border-radius: 16px;
  background: #eef6ff;
  color: #1d4ed8;
  border: 1px solid rgba(59, 130, 246, 0.22);
  font-weight: 600;
}

.deteccion-list {
  display: grid;
  gap: 10px;
}

.deteccion-item {
  display: flex;
  justify-content: space-between;
  padding: 12px 16px;
  border-radius: 14px;
  background: #f8fbff;
  border: 1px solid rgba(59, 130, 246, 0.12);
}

.deteccion-objecto {
  color: #0f172a;
  font-weight: 700;
}

.deteccion-confianza {
  color: #2563eb;
  font-weight: 600;
}

.tips-section {
  padding: 24px 32px 32px;
}

.tips-title {
  font-size: 1rem;
  font-weight: 700;
  color: #0f172a;
  margin-bottom: 14px;
}

.tips-section ul {
  list-style: disc;
  margin: 0;
  padding-left: 20px;
  color: #475569;
  line-height: 1.8;
}

.tips-section li {
  margin-bottom: 10px;
}

@media (min-width: 900px) {
  .overview-panel {
    grid-template-columns: 1.05fr 0.95fr;
  }
}

@media (max-width: 900px) {
  .hero-card {
    flex-direction: column;
    align-items: stretch;
  }
}

@media (max-width: 720px) {
  .page-background {
    padding: 30px 14px;
  }

  .hero-card {
    padding: 24px;
  }

  .card-header,
  .card-body,
  .result-section,
  .tips-section {
    padding-left: 20px;
    padding-right: 20px;
  }
}
</style>
