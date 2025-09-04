"""
AI Orchestrator for RecApp - Insurance Claims Analyzer

This module implements the AI orchestration system that routes intents and 
manages specialized agents for insurance claim analysis and policy consultation.

Based on delibot architecture but adapted for insurance industry use cases.
"""

import os
import json
import logging
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from openai import AzureOpenAI

from .knowledge import query_knowledge_base

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIOrchestrator:
    """
    Main orchestrator that manages intent routing and specialized AI agents
    for insurance claim analysis and policy consultation.
    """
    
    def __init__(self):
        """Initialize the AI Orchestrator with Azure OpenAI client."""
        # Azure OpenAI configuration from environment
        self.endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        self.api_key = os.getenv("AZURE_OPENAI_API_KEY")
        self.api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview")
        self.deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-5-mini")
        
        if not self.endpoint or not self.api_key:
            raise ValueError("Azure OpenAI endpoint and API key are required. Check your .env file.")
        
        # Initialize Azure OpenAI client
        try:
            self.client = AzureOpenAI(
                azure_endpoint=self.endpoint,
                api_key=self.api_key,
                api_version=self.api_version
            )
            logger.info("Azure OpenAI client initialized successfully")
            logger.info(f"Endpoint: {self.endpoint}")
            logger.info(f"Deployment: {self.deployment_name}")
        except Exception as e:
            logger.error(f"Error initializing Azure OpenAI client: {e}")
            raise
    
    def route_intent(self, text: str) -> Dict[str, Any]:
        """
        Route user intent using gpt-5-mini to classify the text into one of three categories:
        - REPORTE_SINIESTRO: Claim reporting
        - CONSULTA_POLIZA: Policy consultation  
        - OTRO: Other/general queries
        
        Args:
            text: User input text to classify
            
        Returns:
            Dictionary with intent classification and confidence
        """
        try:
            logger.info(f"Routing intent for text: {text[:100]}...")
            
            # Intent classification prompt
            classification_prompt = """Analiza el siguiente texto y clasifica la intención del usuario en UNA de estas categorías exactas:

CATEGORÍAS VÁLIDAS:
- REPORTE_SINIESTRO: El usuario está reportando un siniestro, accidente, daño o reclamo relacionado con su seguro. Incluye descripción de eventos, accidentes de auto, robos, daños materiales, etc.
- CONSULTA_POLIZA: El usuario está haciendo preguntas sobre su póliza de seguro, coberturas, términos y condiciones, beneficios, o información general sobre seguros.
- OTRO: Saludos, despedidas, preguntas generales no relacionadas con seguros, o consultas que no encajan en las categorías anteriores.

TEXTO A CLASIFICAR: "{}"

Responde ÚNICAMENTE en formato JSON:
{{
    "intent": "CATEGORIA_DETECTADA",
    "confidence": 0.95,
    "reasoning": "Breve explicación de por qué se eligió esta categoría"
}}""".format(text)

            # Make API call with generous context window
            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[
                    {"role": "system", "content": "Eres un especialista en clasificación de intenciones para seguros. Responde solo en formato JSON válido."},
                    {"role": "user", "content": classification_prompt}
                ],
                max_completion_tokens=130000  # GPT-5-mini maximum supported tokens
                # GPT-5-mini only supports default temperature=1
            )
            
            # Extract and parse the response
            if response.choices and len(response.choices) > 0:
                content = response.choices[0].message.content.strip()
                logger.info(f"Intent classification response: {content}")
                
                try:
                    # Parse JSON response
                    result = json.loads(content)
                    
                    # Validate intent
                    valid_intents = ["REPORTE_SINIESTRO", "CONSULTA_POLIZA", "OTRO"]
                    intent = result.get("intent", "OTRO")
                    
                    if intent not in valid_intents:
                        logger.warning(f"Invalid intent detected: {intent}, defaulting to OTRO")
                        intent = "OTRO"
                    
                    return {
                        "intent": intent,
                        "confidence": result.get("confidence", 0.5),
                        "reasoning": result.get("reasoning", "No reasoning provided")
                    }
                    
                except json.JSONDecodeError:
                    logger.error(f"Failed to parse JSON response: {content}")
                    return {"intent": "OTRO", "confidence": 0.0, "reasoning": "JSON parsing failed"}
                    
            else:
                logger.error("No response from Azure OpenAI")
                return {"intent": "OTRO", "confidence": 0.0, "reasoning": "No response from AI"}
                
        except Exception as e:
            logger.error(f"Error in intent routing: {e}")
            return {"intent": "OTRO", "confidence": 0.0, "reasoning": f"Error: {str(e)}"}
    
    def run_claims_analyst(self, text: str) -> Dict[str, Any]:
        """
        Claims Analyst Agent - Extracts structured data from claim reports.
        
        Args:
            text: User's claim description
            
        Returns:
            Dictionary with structured claim data
        """
        try:
            logger.info("Running Claims Analyst agent...")
            
            analyst_prompt = """Eres un Analista de Siniestros experto. Tu tarea es extraer información estructurada de un reporte de siniestro/reclamo.

TEXTO DEL RECLAMO:
"{}"

Extrae la siguiente información y devuélvela en formato JSON:

{{
    "tipo_siniestro": "Tipo de siniestro (ej: colisión, robo, incendio, etc.)",
    "fecha_siniestro": "Fecha cuando ocurrió el evento (si se menciona)",
    "hora_siniestro": "Hora del evento (si se menciona)",
    "ubicacion": "Lugar donde ocurrió (si se menciona)",
    "vehiculos_involucrados": "Información sobre vehículos (si aplica)",
    "personas_involucradas": "Información sobre personas afectadas",
    "descripcion_danos": "Descripción de daños reportados",
    "circunstancias": "Cómo ocurrió el siniestro",
    "testigos": "Información sobre testigos (si se menciona)",
    "autoridades": "Si intervinieron autoridades (policía, bomberos, etc.)",
    "documentos_mencionados": "Documentos que el usuario menciona tener",
    "monto_estimado": "Estimación de daños en dinero (si se menciona)",
    "urgencia": "Nivel de urgencia (ALTA/MEDIA/BAJA)",
    "proximos_pasos": "Pasos recomendados para el usuario",
    "documentos_requeridos": "Lista de documentos que debe presentar",
    "observaciones": "Notas adicionales importantes"
}}

Si algún campo no se puede determinar del texto, usa "No especificado" como valor.""".format(text)

            # Make API call with generous context window
            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[
                    {"role": "system", "content": "Eres un analista de siniestros profesional. Extrae información de forma precisa y estructurada."},
                    {"role": "user", "content": analyst_prompt}
                ],
                max_completion_tokens=130000  # GPT-5-mini maximum supported tokens
                # GPT-5-mini only supports default temperature=1
            )
            
            if response.choices and len(response.choices) > 0:
                content = response.choices[0].message.content.strip()
                logger.info("Claims analysis completed successfully")
                
                try:
                    result = json.loads(content)
                    return {
                        "success": True,
                        "analysis": result,
                        "agent": "Claims Analyst"
                    }
                except json.JSONDecodeError:
                    logger.error(f"Failed to parse claims analysis JSON: {content}")
                    return {
                        "success": False,
                        "error": "JSON parsing failed",
                        "raw_response": content,
                        "agent": "Claims Analyst"
                    }
            else:
                logger.error("No response from Claims Analyst")
                return {
                    "success": False,
                    "error": "No response from AI",
                    "agent": "Claims Analyst"
                }
                
        except Exception as e:
            logger.error(f"Error in Claims Analyst: {e}")
            return {
                "success": False,
                "error": str(e),
                "agent": "Claims Analyst"
            }
    
    def run_policy_advisor(self, text: str, context: str = "") -> Dict[str, Any]:
        """
        Policy Advisor Agent - Answers policy-related questions using RAG.
        
        Args:
            text: User's policy question
            context: Relevant context from knowledge base
            
        Returns:
            Dictionary with policy advice and information
        """
        try:
            logger.info("Running Policy Advisor agent...")
            
            # If no context provided, try to get it from knowledge base
            if not context:
                try:
                    context = query_knowledge_base(text)
                    if not context:
                        context = "No se encontró información específica en la base de conocimientos."
                except:
                    context = "Sistema de base de conocimientos no disponible. Proporcionaré respuesta basada en conocimiento general de seguros."
            
            advisor_prompt = """Eres un Asesor de Pólizas experto en seguros. Tu tarea es responder preguntas sobre pólizas de seguro usando la información proporcionada.

PREGUNTA DEL USUARIO:
"{}"

INFORMACIÓN RELEVANTE DE LA PÓLIZA:
{}

Proporciona una respuesta completa y profesional que incluya:
1. Respuesta directa a la pregunta
2. Explicación detallada basada en la información de la póliza
3. Ejemplos prácticos si es relevante
4. Información adicional útil
5. Próximos pasos recomendados (si aplica)

Responde en formato JSON:
{{
    "respuesta_directa": "Respuesta concisa a la pregunta",
    "explicacion_detallada": "Explicación completa basada en la póliza",
    "ejemplos": "Ejemplos prácticos si son relevantes",
    "informacion_adicional": "Información complementaria útil",
    "proximos_pasos": "Pasos recomendados para el usuario",
    "referencias_poliza": "Referencias específicas de la póliza consultada",
    "nivel_confianza": "ALTA/MEDIA/BAJA - basado en la información disponible"
}}""".format(text, context)

            # Make API call with generous context window
            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[
                    {"role": "system", "content": "Eres un asesor de pólizas de seguros profesional. Proporciona información precisa y útil."},
                    {"role": "user", "content": advisor_prompt}
                ],
                max_completion_tokens=130000  # GPT-5-mini maximum supported tokens
                # GPT-5-mini only supports default temperature=1
            )
            
            if response.choices and len(response.choices) > 0:
                content = response.choices[0].message.content.strip()
                logger.info("Policy advice completed successfully")
                
                try:
                    result = json.loads(content)
                    return {
                        "success": True,
                        "advice": result,
                        "context_used": context,
                        "agent": "Policy Advisor"
                    }
                except json.JSONDecodeError:
                    logger.error(f"Failed to parse policy advice JSON: {content}")
                    return {
                        "success": False,
                        "error": "JSON parsing failed",
                        "raw_response": content,
                        "context_used": context,
                        "agent": "Policy Advisor"
                    }
            else:
                logger.error("No response from Policy Advisor")
                return {
                    "success": False,
                    "error": "No response from AI",
                    "context_used": context,
                    "agent": "Policy Advisor"
                }
                
        except Exception as e:
            logger.error(f"Error in Policy Advisor: {e}")
            return {
                "success": False,
                "error": str(e),
                "context_used": context,
                "agent": "Policy Advisor"
            }
    
    def handle_other_intent(self, text: str) -> Dict[str, Any]:
        """
        Handle general queries that don't fit into specific categories.
        
        Args:
            text: User's general query
            
        Returns:
            Dictionary with general response
        """
        logger.info("Handling general query...")
        
        return {
            "success": True,
            "response": "Hola, soy el asistente de RecApp para análisis de reclamos de seguros. Puedo ayudarte con:\n\n"
                      "📋 **Reportar un Siniestro**: Describe el incidente y te ayudo a estructurar tu reclamo\n"
                      "📑 **Consultar tu Póliza**: Pregunta sobre coberturas, términos y condiciones\n\n"
                      "¿En qué puedo asistirte hoy?",
            "agent": "General Assistant"
        }
    
    def analyze_request(self, text: str) -> Dict[str, Any]:
        """
        Main orchestration method that routes requests to appropriate agents.
        
        Args:
            text: User input text
            
        Returns:
            Dictionary with complete analysis and response
        """
        try:
            logger.info(f"Starting request analysis for: {text[:100]}...")
            
            # Step 1: Route intent
            intent_result = self.route_intent(text)
            logger.info(f"Intent routed to: {intent_result['intent']} (confidence: {intent_result['confidence']})")
            
            # Step 2: Execute appropriate agent based on intent
            if intent_result["intent"] == "REPORTE_SINIESTRO":
                agent_result = self.run_claims_analyst(text)
            elif intent_result["intent"] == "CONSULTA_POLIZA":
                agent_result = self.run_policy_advisor(text)
            else:  # OTRO
                agent_result = self.handle_other_intent(text)
            
            # Step 3: Combine results
            return {
                "intent_classification": intent_result,
                "agent_response": agent_result,
                "timestamp": "",  # Will be added by main.py
                "request_id": "",  # Will be added by main.py
                "success": agent_result.get("success", True)
            }
            
        except Exception as e:
            logger.error(f"Error in request analysis: {e}")
            return {
                "intent_classification": {"intent": "OTRO", "confidence": 0.0, "reasoning": "Error in analysis"},
                "agent_response": {
                    "success": False,
                    "error": str(e),
                    "agent": "System Error"
                },
                "timestamp": "",
                "request_id": "",
                "success": False
            }

# Global instance
orchestrator_instance = None

def get_orchestrator() -> AIOrchestrator:
    """Get the global orchestrator instance."""
    global orchestrator_instance
    if orchestrator_instance is None:
        orchestrator_instance = AIOrchestrator()
    return orchestrator_instance