# Manifiesto de Desarrollo: "recapp" - Analizador Inteligente de Reclamos

## 0. Contexto y Recursos de Referencia

**Objetivo:** Este documento guiará la creación de la aplicación "recapp". Para acelerar el desarrollo, se utilizarán como referencia tres proyectos preexistentes.

**Rutas de los Proyectos de Referencia:**
1.  **Conexión a Azure (`pruebagpt5azure`):**
    -   **Ruta:** `C:\Users\jamor\Downloads\recanalyzer\pruebagpt5azure`
    -   **Utilidad:** De aquí se debe tomar la lógica de conexión con el SDK de `openai` para Azure. El archivo `chat.py` de este proyecto contiene el código exacto para instanciar el cliente `AzureOpenAI` con las variables de entorno, la clave de API y el endpoint.

2.  **Lógica de Orquestación (`delibot`):**
    -   **Ruta:** `C:\Users\jamor\Downloads\recanalyzer\delibot`
    -   **Utilidad:** Este proyecto es la inspiración principal para la arquitectura de IA. De aquí se debe tomar la lógica de **ruteo de intenciones**. Analizar cómo `delibot` primero clasifica una entrada y luego la dirige a un especialista. También se puede tomar como referencia su uso de un modelo de embedding local (`MiniLM`) y una base de datos vectorial (ChromaDB) para el RAG.

3.  **Inspiración de Frontend (`local_client`):**
    -   **Ruta:** `C:\Users\jamor\Downloads\recanalyzer\local_client`
    -   **Utilidad:** Aunque crearemos una nueva interfaz con Tailwind CSS, el archivo `main_local_cliente.py` de este proyecto contiene un buen ejemplo de una interfaz de chat limpia y funcional construida con HTML y JavaScript puro. Sirve como inspiración para la estructura y la estética.

## 1. Visión General del Proyecto

**Objetivo:** Crear una aplicación web de página única (SPA) llamada "recapp". Esta aplicación servirá como una demostración de concepto (PoC) de un sistema de IA avanzado para la industria de seguros. La aplicación analizará el texto de un reclamo o consulta de un cliente, identificará la intención del usuario y la enrutará a un agente de IA especializado para obtener una respuesta estructurada e inteligente.

**Stack Tecnológico Principal:**
- **Backend:** Python con FastAPI.
- **Frontend:** HTML, Tailwind CSS (vía CDN para simplicidad), y JavaScript puro (Vanilla JS).
- **Orquestación de IA:** SDK de `openai` para conectar con `gpt-5-mini` en Azure.
- **RAG Local:**
    - **Embeddings:** `sentence-transformers/all-MiniLM-L6-v2`.
    - **Vector Store:** ChromaDB (en modo local/en memoria).

## 2. Arquitectura de la IA: "Router de Intenciones"

El núcleo de la aplicación es un orquestador que emula la lógica de sistemas como Delibot.

1.  **Recepción:** El backend recibe un texto del usuario.
2.  **Clasificación (Router):** Se realiza una primera llamada a `gpt-5-mini` con un prompt específico para clasificar la intención del texto en una de tres categorías: `REPORTE_SINIESTRO`, `CONSULTA_POLIZA`, u `OTRO`. La respuesta debe ser un JSON.
3.  **Ruteo y Ejecución:**
    - Si la intención es `REPORTE_SINIESTRO`, se llama a un segundo agente de IA (el "Analista") con un prompt diseñado para extraer datos estructurados del reclamo.
    - Si la intención es `CONSULTA_POLIZA`, se activa un flujo de RAG (Retrieval-Augmented Generation):
        a. Se genera un embedding del texto del usuario usando el modelo local `MiniLM`.
        b. Se busca en la base de datos de ChromaDB el fragmento de conocimiento más relevante.
        c. Se llama a un tercer agente de IA (el "Asesor") con un prompt que incluye tanto la pregunta original como el contexto recuperado de ChromaDB.
    - Si la intención es `OTRO`, se devuelve una respuesta predefinida.

## 3. Estructura de Archivos Final

La aplicación final se construirá en una nueva carpeta `C:\Users\jamor\Downloads\recanalyzer\recapp\` y tendrá la siguiente estructura:

```
/recapp/
|-- main.py             # Servidor FastAPI, endpoints y lógica de orquestación.
|-- core/
|   |-- __init__.py
|   |-- ai_orchestrator.py # Contiene toda la lógica de IA: router, agentes, RAG.
|   |-- knowledge.py      # Funciones para inicializar y consultar ChromaDB.
|-- static/
|   |-- index.html        # La interfaz de usuario.
|   |-- style.css         # (Opcional) Estilos CSS adicionales.
|   |-- script.js         # Lógica del frontend para comunicarse con el backend.
|-- knowledge_base/
|   |-- poliza_ejemplo.txt # El documento de texto para alimentar la base de conocimiento.
|-- .env                  # Variables de entorno (claves de API).
|-- requirements.txt      # Dependencias del proyecto.
|-- start.bat             # Script para iniciar todo el sistema.
```

## 4. Fases de Desarrollo

El proyecto se construirá en tres fases secuenciales. Cada fase será activada por un prompt específico.

- **Fase 1: El Cerebro y el Esqueleto.** Se creará toda la lógica del backend: la estructura de carpetas, el servidor FastAPI, el orquestador de IA, el sistema RAG con ChromaDB y MiniLM, y la conexión con Azure. Esta fase se centrará únicamente en la funcionalidad pura, probada a través de la interfaz de documentación de FastAPI (`/docs`).

- **Fase 2: La Cara y la Interacción.** Se construirá el frontend. Se creará el archivo `index.html` con una interfaz limpia y profesional inspirada en diseños de chat modernos. Se usará Tailwind CSS para el estilo y se escribirá el `script.js` para manejar la interacción del usuario y las llamadas asíncronas al backend.

- **Fase 3: El Encendido.** Se creará el script `start.bat` que automatizará el proceso de inicio: creación/activación del entorno virtual, instalación de dependencias y lanzamiento del servidor FastAPI con Uvicorn.
