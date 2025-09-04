"""
RecApp - Test version without RAG for Phase 1 testing
Simplified version to test core functionality without ChromaDB dependencies
"""

import os
import uuid
import logging
from datetime import datetime
from typing import Dict, Any, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uvicorn

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Simplified AI Orchestrator for testing
from dotenv import load_dotenv
from openai import AzureOpenAI
import json

load_dotenv()

class SimpleOrchestrator:
    def __init__(self):
        self.endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        self.api_key = os.getenv("AZURE_OPENAI_API_KEY")
        self.api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview")
        self.deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-5-mini")
        
        if not self.endpoint or not self.api_key:
            logger.warning("Azure OpenAI credentials not found. Using mock responses.")
            self.client = None
        else:
            try:
                self.client = AzureOpenAI(
                    azure_endpoint=self.endpoint,
                    api_key=self.api_key,
                    api_version=self.api_version
                )
                logger.info("Azure OpenAI client initialized successfully")
            except Exception as e:
                logger.error(f"Error initializing Azure OpenAI: {e}")
                self.client = None
    
    def analyze_request(self, text: str) -> Dict[str, Any]:
        """Simplified analysis for testing"""
        try:
            if not self.client:
                # Mock response for testing without Azure credentials
                if "accidente" in text.lower() or "siniestro" in text.lower() or "choque" in text.lower():
                    intent = "REPORTE_SINIESTRO"
                elif "poliza" in text.lower() or "cobertura" in text.lower() or "seguro" in text.lower():
                    intent = "CONSULTA_POLIZA" 
                else:
                    intent = "OTRO"
                
                return {
                    "success": True,
                    "intent_classification": {
                        "intent": intent,
                        "confidence": 0.8,
                        "reasoning": f"Mock classification based on keywords"
                    },
                    "agent_response": {
                        "success": True,
                        "response": f"[MODO TEST] Detecté que tu consulta es de tipo {intent}. Esta es una respuesta de prueba sin Azure OpenAI.",
                        "agent": "Test Agent"
                    }
                }
            
            # Real Azure OpenAI analysis (simplified)
            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[
                    {"role": "system", "content": "Analiza este texto sobre seguros y responde con la intención: REPORTE_SINIESTRO, CONSULTA_POLIZA u OTRO"},
                    {"role": "user", "content": text}
                ],
                max_completion_tokens=500
            )
            
            intent_response = response.choices[0].message.content
            
            return {
                "success": True,
                "intent_classification": {
                    "intent": "CONSULTA_POLIZA",  # Simplified for testing
                    "confidence": 0.9,
                    "reasoning": "Azure OpenAI analysis"
                },
                "agent_response": {
                    "success": True,
                    "response": intent_response,
                    "agent": "Azure OpenAI Agent"
                }
            }
            
        except Exception as e:
            logger.error(f"Error in analysis: {e}")
            return {
                "success": False,
                "intent_classification": {
                    "intent": "OTRO",
                    "confidence": 0.0,
                    "reasoning": f"Error: {str(e)}"
                },
                "agent_response": {
                    "success": False,
                    "error": str(e),
                    "agent": "Error Handler"
                }
            }

# Pydantic models
class AnalysisRequest(BaseModel):
    text: str
    session_id: str = None

class AnalysisResponse(BaseModel):
    success: bool
    request_id: str
    session_id: str
    timestamp: str
    intent_classification: Dict[str, Any]
    agent_response: Dict[str, Any]
    error: Optional[str] = None

# Create FastAPI app
app = FastAPI(
    title="RecApp Test - Insurance Claims Analyzer",
    description="Test version for Phase 1 validation",
    version="1.0.0-test"
)

# Global orchestrator
orchestrator = None

@app.on_event("startup")
async def startup():
    global orchestrator
    logger.info("🚀 Starting RecApp Test Mode")
    orchestrator = SimpleOrchestrator()
    logger.info("✅ Test orchestrator initialized")

@app.get("/", response_class=HTMLResponse)
async def root():
    return HTMLResponse(content="""
    <html>
        <head><title>RecApp Test</title></head>
        <body style="font-family: Arial; margin: 40px;">
            <h1>🧪 RecApp - Phase 1 Test Mode</h1>
            <p>La API está funcionando correctamente!</p>
            <h2>Endpoints disponibles:</h2>
            <ul>
                <li><a href="/docs">📖 Documentación API (/docs)</a></li>
                <li><a href="/health">💓 Health Check (/health)</a></li>
                <li><a href="/test?text=Tuve un accidente con mi auto">🚗 Test Siniestro</a></li>
                <li><a href="/test?text=Que cubre mi poliza de responsabilidad civil">📋 Test Póliza</a></li>
            </ul>
            <h2>Cómo probar:</h2>
            <p>Usa el endpoint <code>/analyze</code> con POST y un JSON como:</p>
            <pre>{"text": "Tuve un accidente con mi auto ayer"}</pre>
        </body>
    </html>
    """)

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "RecApp Test",
        "version": "1.0.0-test",
        "timestamp": datetime.now().isoformat(),
        "mode": "Phase 1 Testing"
    }

@app.get("/test")
async def quick_test(text: str = "Tuve un accidente con mi auto"):
    """Quick test endpoint"""
    result = orchestrator.analyze_request(text)
    result["request_id"] = str(uuid.uuid4())
    result["timestamp"] = datetime.now().isoformat()
    return result

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_request(request: AnalysisRequest):
    """Main analysis endpoint"""
    try:
        request_id = str(uuid.uuid4())
        session_id = request.session_id or str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        
        logger.info(f"📥 Test analysis - ID: {request_id[:8]}...")
        logger.info(f"📝 Input: {request.text[:100]}...")
        
        if not request.text.strip():
            raise HTTPException(status_code=400, detail="Text is required")
        
        result = orchestrator.analyze_request(request.text.strip())
        
        return AnalysisResponse(
            success=result["success"],
            request_id=request_id,
            session_id=session_id,
            timestamp=timestamp,
            intent_classification=result["intent_classification"],
            agent_response=result["agent_response"],
            error=result.get("error")
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error in analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(
        "main_test:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )