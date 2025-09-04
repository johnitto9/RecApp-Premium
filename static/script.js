/**
 * RecApp Premium - Advanced JavaScript for Document Upload and Analysis
 * Handles drag-and-drop file uploads, form data submission, and dynamic UI updates
 */

class RecAppPremium {
    constructor() {
        this.uploadZone = document.getElementById('upload-zone');
        this.fileInput = document.getElementById('file-input');
        this.processingStatus = document.getElementById('processing-status');
        this.resultsSection = document.getElementById('results-section');
        this.errorSection = document.getElementById('error-section');
        
        this.initializeEventListeners();
        this.setupDragAndDrop();
    }

    /**
     * Initialize all event listeners
     */
    initializeEventListeners() {
        // File input change event
        this.fileInput.addEventListener('change', (event) => {
            const file = event.target.files[0];
            if (file) {
                this.handleFileUpload(file);
            }
        });

        // Upload zone click event
        this.uploadZone.addEventListener('click', () => {
            this.fileInput.click();
        });

        // Retry button event
        const retryButton = document.getElementById('retry-button');
        if (retryButton) {
            retryButton.addEventListener('click', () => {
                this.resetToUploadState();
            });
        }

        // Prevent default form submission
        document.addEventListener('submit', (event) => {
            event.preventDefault();
        });
    }

    /**
     * Setup drag and drop functionality
     */
    setupDragAndDrop() {
        const events = ['dragenter', 'dragover', 'dragleave', 'drop'];
        
        events.forEach(eventName => {
            this.uploadZone.addEventListener(eventName, this.preventDefaults, false);
            document.body.addEventListener(eventName, this.preventDefaults, false);
        });

        // Highlight drop zone when item is dragged over it
        ['dragenter', 'dragover'].forEach(eventName => {
            this.uploadZone.addEventListener(eventName, () => {
                this.uploadZone.classList.add('drag-over');
            });
        });

        ['dragleave', 'drop'].forEach(eventName => {
            this.uploadZone.addEventListener(eventName, () => {
                this.uploadZone.classList.remove('drag-over');
            });
        });

        // Handle dropped files
        this.uploadZone.addEventListener('drop', (event) => {
            const files = event.dataTransfer.files;
            if (files.length > 0) {
                this.handleFileUpload(files[0]);
            }
        });
    }

    /**
     * Prevent default drag behaviors
     */
    preventDefaults(event) {
        event.preventDefault();
        event.stopPropagation();
    }

    /**
     * Validate file before upload
     */
    validateFile(file) {
        const allowedTypes = ['.pdf', '.docx', '.txt'];
        const maxSize = 10 * 1024 * 1024; // 10MB

        // Check file extension
        const fileExtension = '.' + file.name.split('.').pop().toLowerCase();
        if (!allowedTypes.includes(fileExtension)) {
            throw new Error(`Formato de archivo no soportado. Formatos permitidos: ${allowedTypes.join(', ')}`);
        }

        // Check file size
        if (file.size > maxSize) {
            throw new Error(`El archivo es demasiado grande. Tamaño máximo: ${maxSize / 1024 / 1024}MB`);
        }

        return true;
    }

    /**
     * Handle file upload process
     */
    async handleFileUpload(file) {
        try {
            // Validate file
            this.validateFile(file);

            // Show processing status
            this.showProcessingStatus(file);

            // Upload file
            const response = await this.uploadFile(file);

            // Show results
            this.showResults(response);

        } catch (error) {
            console.error('File upload error:', error);
            this.showError(error.message || 'Error al procesar el archivo');
        }
    }

    /**
     * Show processing status
     */
    showProcessingStatus(file) {
        // Hide other sections
        this.hideAllSections();
        
        // Show processing section
        this.processingStatus.classList.remove('hidden');

        // Update file info
        const fileInfo = document.getElementById('file-info');
        const fileSize = this.formatFileSize(file.size);
        const fileType = file.type || 'Desconocido';
        
        fileInfo.innerHTML = `
            <div class="bg-blue-50 rounded-lg p-3 inline-block">
                <strong>Archivo:</strong> ${file.name}<br>
                <strong>Tamaño:</strong> ${fileSize}<br>
                <strong>Tipo:</strong> ${fileType}
            </div>
        `;

        // Update processing message with dynamic text
        this.animateProcessingMessage();
    }

    /**
     * Animate processing message
     */
    animateProcessingMessage() {
        const messages = [
            'Extrayendo texto del documento...',
            'Analizando contenido con IA...',
            'Clasificando intención...',
            'Ejecutando agente especializado...',
            'Generando análisis detallado...'
        ];

        let messageIndex = 0;
        const processingMessage = document.getElementById('processing-message');

        const updateMessage = () => {
            processingMessage.textContent = messages[messageIndex];
            messageIndex = (messageIndex + 1) % messages.length;
        };

        // Update message immediately and then every 3 seconds
        updateMessage();
        this.processingInterval = setInterval(updateMessage, 3000);
    }

    /**
     * Upload file to server
     */
    async uploadFile(file) {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch('/analyze', {
            method: 'POST',
            body: formData,
            headers: {
                // Don't set Content-Type, let the browser set it with boundary
            }
        });

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Error del servidor: ${response.status}`);
        }

        return await response.json();
    }

    /**
     * Show analysis results
     */
    showResults(data) {
        // Clear processing interval
        if (this.processingInterval) {
            clearInterval(this.processingInterval);
        }

        // Hide other sections
        this.hideAllSections();
        
        // Show results section
        this.resultsSection.classList.remove('hidden');

        // Populate document info
        this.populateDocumentInfo(data);

        // Populate intent classification
        this.populateIntentClassification(data.intent_classification);

        // Populate AI analysis
        this.populateAIAnalysis(data.agent_response);
    }

    /**
     * Populate document information
     */
    populateDocumentInfo(data) {
        document.getElementById('doc-filename').textContent = data.filename;
        document.getElementById('doc-type').textContent = data.file_type.toUpperCase();
        document.getElementById('doc-length').textContent = this.formatTextLength(data.text_length);
    }

    /**
     * Populate intent classification information
     */
    populateIntentClassification(intentData) {
        const intentType = document.getElementById('intent-type');
        const confidenceBar = document.getElementById('confidence-bar');
        const confidenceText = document.getElementById('confidence-text');
        const intentReasoning = document.getElementById('intent-reasoning');

        // Set intent type with appropriate styling
        const intentLabels = {
            'REPORTE_SINIESTRO': '🚗 Reporte de Siniestro',
            'CONSULTA_POLIZA': '📋 Consulta de Póliza',
            'OTRO': '❓ Consulta General'
        };

        const intentColors = {
            'REPORTE_SINIESTRO': 'text-red-600',
            'CONSULTA_POLIZA': 'text-blue-600',
            'OTRO': 'text-gray-600'
        };

        intentType.textContent = intentLabels[intentData.intent] || intentData.intent;
        intentType.className = `text-2xl font-bold ${intentColors[intentData.intent] || 'text-gray-600'}`;

        // Set confidence bar
        const confidence = Math.round(intentData.confidence * 100);
        confidenceBar.style.width = `${confidence}%`;
        
        const confidenceColor = confidence >= 80 ? 'bg-green-500' : 
                               confidence >= 60 ? 'bg-yellow-500' : 'bg-red-500';
        confidenceBar.className = `h-3 rounded-full transition-all duration-500 ${confidenceColor}`;
        
        confidenceText.textContent = `${confidence}%`;
        confidenceText.className = `text-sm font-semibold ${confidence >= 80 ? 'text-green-700' : 
                                   confidence >= 60 ? 'text-yellow-700' : 'text-red-700'}`;

        // Set reasoning
        intentReasoning.textContent = intentData.reasoning || 'No se proporcionó razonamiento';
    }

    /**
     * Populate AI analysis results
     */
    populateAIAnalysis(agentResponse) {
        const agentName = document.getElementById('agent-name');
        const analysisContent = document.getElementById('analysis-content');

        // Set agent name
        agentName.textContent = agentResponse.agent || 'Agente IA';

        // Clear previous content
        analysisContent.innerHTML = '';

        if (agentResponse.success) {
            // Handle different response types
            if (agentResponse.analysis) {
                // Claims Analyst response
                this.renderClaimsAnalysis(analysisContent, agentResponse.analysis);
            } else if (agentResponse.advice) {
                // Policy Advisor response
                this.renderPolicyAdvice(analysisContent, agentResponse.advice);
            } else if (agentResponse.response) {
                // General response
                this.renderGeneralResponse(analysisContent, agentResponse.response);
            }
        } else {
            // Show error
            analysisContent.innerHTML = `
                <div class="bg-red-50 border border-red-200 rounded-lg p-4">
                    <h4 class="font-semibold text-red-800 mb-2">Error en el Análisis</h4>
                    <p class="text-red-700">${agentResponse.error || 'Error desconocido'}</p>
                </div>
            `;
        }
    }

    /**
     * Render claims analysis results
     */
    renderClaimsAnalysis(container, analysis) {
        const fields = [
            { key: 'tipo_siniestro', label: 'Tipo de Siniestro', icon: '🚗' },
            { key: 'fecha_siniestro', label: 'Fecha del Siniestro', icon: '📅' },
            { key: 'ubicacion', label: 'Ubicación', icon: '📍' },
            { key: 'descripcion_danos', label: 'Descripción de Daños', icon: '⚠️' },
            { key: 'circunstancias', label: 'Circunstancias', icon: '📝' },
            { key: 'urgencia', label: 'Nivel de Urgencia', icon: '🚨' },
            { key: 'proximos_pasos', label: 'Próximos Pasos', icon: '➡️' },
            { key: 'documentos_requeridos', label: 'Documentos Requeridos', icon: '📄' }
        ];

        fields.forEach(field => {
            const value = analysis[field.key];
            if (value && value !== 'No especificado') {
                const fieldHtml = `
                    <div class="bg-gray-50 rounded-lg p-4">
                        <h4 class="font-semibold text-gray-800 mb-2 flex items-center">
                            <span class="mr-2">${field.icon}</span>
                            ${field.label}
                        </h4>
                        <p class="text-gray-700">${value}</p>
                    </div>
                `;
                container.innerHTML += fieldHtml;
            }
        });
    }

    /**
     * Render policy advice results
     */
    renderPolicyAdvice(container, advice) {
        const sections = [
            { key: 'respuesta_directa', label: 'Respuesta Directa', icon: '💡' },
            { key: 'explicacion_detallada', label: 'Explicación Detallada', icon: '📖' },
            { key: 'ejemplos', label: 'Ejemplos', icon: '📋' },
            { key: 'informacion_adicional', label: 'Información Adicional', icon: '➕' },
            { key: 'proximos_pasos', label: 'Próximos Pasos', icon: '➡️' }
        ];

        sections.forEach(section => {
            const value = advice[section.key];
            if (value && value !== 'No especificado') {
                const sectionHtml = `
                    <div class="bg-gray-50 rounded-lg p-4">
                        <h4 class="font-semibold text-gray-800 mb-2 flex items-center">
                            <span class="mr-2">${section.icon}</span>
                            ${section.label}
                        </h4>
                        <p class="text-gray-700">${value}</p>
                    </div>
                `;
                container.innerHTML += sectionHtml;
            }
        });

        // Add confidence level if available
        if (advice.nivel_confianza) {
            const confidenceColors = {
                'ALTA': 'bg-green-100 text-green-800',
                'MEDIA': 'bg-yellow-100 text-yellow-800',
                'BAJA': 'bg-red-100 text-red-800'
            };
            
            const confidenceClass = confidenceColors[advice.nivel_confianza] || 'bg-gray-100 text-gray-800';
            
            container.innerHTML += `
                <div class="mt-4 text-center">
                    <span class="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${confidenceClass}">
                        Nivel de Confianza: ${advice.nivel_confianza}
                    </span>
                </div>
            `;
        }
    }

    /**
     * Render general response
     */
    renderGeneralResponse(container, response) {
        container.innerHTML = `
            <div class="bg-blue-50 rounded-lg p-4">
                <h4 class="font-semibold text-blue-800 mb-2 flex items-center">
                    <span class="mr-2">💬</span>
                    Respuesta del Asistente
                </h4>
                <p class="text-blue-700 whitespace-pre-wrap">${response}</p>
            </div>
        `;
    }

    /**
     * Show error message
     */
    showError(message) {
        // Clear processing interval
        if (this.processingInterval) {
            clearInterval(this.processingInterval);
        }

        // Hide other sections
        this.hideAllSections();
        
        // Show error section
        this.errorSection.classList.remove('hidden');
        
        // Update error message
        document.getElementById('error-message').textContent = message;
    }

    /**
     * Hide all sections
     */
    hideAllSections() {
        this.processingStatus.classList.add('hidden');
        this.resultsSection.classList.add('hidden');
        this.errorSection.classList.add('hidden');
    }

    /**
     * Reset to upload state
     */
    resetToUploadState() {
        // Clear file input
        this.fileInput.value = '';
        
        // Hide all sections
        this.hideAllSections();
        
        // Clear any processing intervals
        if (this.processingInterval) {
            clearInterval(this.processingInterval);
        }
        
        // Remove drag-over class if present
        this.uploadZone.classList.remove('drag-over');
    }

    /**
     * Format file size for display
     */
    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    /**
     * Format text length for display
     */
    formatTextLength(length) {
        if (length < 1000) {
            return `${length} caracteres`;
        } else if (length < 1000000) {
            return `${(length / 1000).toFixed(1)}K caracteres`;
        } else {
            return `${(length / 1000000).toFixed(1)}M caracteres`;
        }
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    const app = new RecAppPremium();
    console.log('🏆 RecApp Premium initialized successfully!');
    
    // Add some visual feedback for development
    if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
        console.log('🔧 Running in development mode');
    }
});