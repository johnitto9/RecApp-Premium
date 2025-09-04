"""
RecApp - Intelligent Insurance Document Analyzer
Advanced document processing system with file upload capabilities
Supports PDF, DOCX, and TXT documents with AI-powered analysis
"""

import os
import uuid
import logging
import tempfile
from datetime import datetime
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Dict, Any, Optional

from fastapi import FastAPI, HTTPException, Request, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
import uvicorn

# Document processing imports
import pypdf
from docx import Document

from core.ai_orchestrator import get_orchestrator
from core.knowledge import initialize_vector_db
from monitoring import get_monitor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Handles extraction of text from various document formats"""
    
    SUPPORTED_FORMATS = {'.txt', '.pdf', '.docx'}
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    
    @classmethod
    async def extract_text_from_file(cls, file: UploadFile) -> str:
        """
        Extract text content from uploaded file based on its extension.
        
        Args:
            file: FastAPI UploadFile object
            
        Returns:
            Extracted text content
            
        Raises:
            HTTPException: If file format is unsupported or processing fails
        """
        try:
            # Validate file size
            contents = await file.read()
            if len(contents) > cls.MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=413,
                    detail=f"File size exceeds maximum limit of {cls.MAX_FILE_SIZE // 1024 // 1024}MB"
                )
            
            # Reset file pointer
            await file.seek(0)
            
            # Get file extension
            file_extension = Path(file.filename).suffix.lower()
            
            if file_extension not in cls.SUPPORTED_FORMATS:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported file format. Supported formats: {', '.join(cls.SUPPORTED_FORMATS)}"
                )
            
            logger.info(f"Processing {file_extension} file: {file.filename}")
            
            # Process based on file type
            if file_extension == '.txt':
                return await cls._extract_from_txt(file)
            elif file_extension == '.pdf':
                return await cls._extract_from_pdf(file)
            elif file_extension == '.docx':
                return await cls._extract_from_docx(file)
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error processing file {file.filename}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Error processing file: {str(e)}"
            )
    
    @staticmethod
    async def _extract_from_txt(file: UploadFile) -> str:
        """Extract text from TXT file"""
        try:
            contents = await file.read()
            # Try different encodings
            for encoding in ['utf-8', 'latin-1', 'cp1252']:
                try:
                    return contents.decode(encoding)
                except UnicodeDecodeError:
                    continue
            raise ValueError("Could not decode text file with common encodings")
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error reading TXT file: {str(e)}")
    
    @staticmethod
    async def _extract_from_pdf(file: UploadFile) -> str:
        """Extract text from PDF file"""
        try:
            contents = await file.read()
            
            # Create temporary file for PDF processing
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp_file:
                temp_file.write(contents)
                temp_path = temp_file.name
            
            try:
                # Extract text using pypdf
                with open(temp_path, 'rb') as pdf_file:
                    pdf_reader = pypdf.PdfReader(pdf_file)
                    
                    if len(pdf_reader.pages) == 0:
                        raise ValueError("PDF file contains no pages")
                    
                    text_parts = []
                    for page_num, page in enumerate(pdf_reader.pages):
                        page_text = page.extract_text()
                        if page_text.strip():
                            text_parts.append(f"--- Página {page_num + 1} ---\n{page_text}")
                    
                    if not text_parts:
                        raise ValueError("No text could be extracted from PDF")
                    
                    return "\n\n".join(text_parts)
                    
            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_path)
                except:
                    pass
                    
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error reading PDF file: {str(e)}")
    
    @staticmethod
    async def _extract_from_docx(file: UploadFile) -> str:
        """Extract text from DOCX file"""
        try:
            contents = await file.read()
            
            # Create temporary file for DOCX processing
            with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as temp_file:
                temp_file.write(contents)
                temp_path = temp_file.name
            
            try:
                # Extract text using python-docx
                doc = Document(temp_path)
                
                text_parts = []
                for paragraph in doc.paragraphs:
                    if paragraph.text.strip():
                        text_parts.append(paragraph.text)
                
                # Also extract text from tables
                for table in doc.tables:
                    for row in table.rows:
                        row_text = []
                        for cell in row.cells:
                            if cell.text.strip():
                                row_text.append(cell.text.strip())
                        if row_text:
                            text_parts.append(" | ".join(row_text))
                
                if not text_parts:
                    raise ValueError("No text could be extracted from DOCX")
                
                return "\n".join(text_parts)
                
            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_path)
                except:
                    pass
                    
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error reading DOCX file: {str(e)}")

# Pydantic models for API
class DocumentAnalysisResponse(BaseModel):
    success: bool
    request_id: str
    timestamp: str
    filename: str
    file_type: str
    text_length: int
    intent_classification: Dict[str, Any]
    agent_response: Dict[str, Any]
    error: Optional[str] = None

# Lifespan context manager for startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle - startup and shutdown events."""
    
    # Startup
    logger.info("🚀 Starting RecApp - Premium Insurance Document Analyzer")
    logger.info("=" * 60)
    
    try:
        # Initialize knowledge base
        logger.info("📚 Initializing ChromaDB knowledge base...")
        kb_success = initialize_vector_db()
        if kb_success:
            logger.info("✅ Knowledge base initialized successfully")
        else:
            logger.warning("⚠️ Knowledge base initialization failed - continuing without RAG")
        
        # Initialize AI Orchestrator
        logger.info("🧠 Initializing AI Orchestrator...")
        orchestrator = get_orchestrator()
        logger.info("✅ AI Orchestrator initialized successfully")
        
        # Log supported formats
        supported = ", ".join(DocumentProcessor.SUPPORTED_FORMATS)
        logger.info(f"📄 Supported document formats: {supported}")
        logger.info(f"📏 Maximum file size: {DocumentProcessor.MAX_FILE_SIZE // 1024 // 1024}MB")
        
        logger.info("=" * 60)
        logger.info("🟢 RecApp Premium is ready to analyze documents!")
        logger.info("📖 Access API documentation at: http://localhost:8000/docs")
        logger.info("🌐 Access premium interface at: http://localhost:8000")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize RecApp: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("🔴 Shutting down RecApp Premium...")

# Create FastAPI app with lifespan
app = FastAPI(
    title="RecApp Premium - Insurance Document Analyzer",
    description="AI-powered premium system for analyzing insurance documents with drag-and-drop capabilities",
    version="2.0.0-Premium",
    lifespan=lifespan
)

# Mount static files (for frontend)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the premium HTML interface."""
    try:
        with open("static/index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        logger.error("Frontend HTML file not found")
        return HTMLResponse(
            content="""
            <html>
                <head><title>RecApp Premium</title></head>
                <body style="font-family: Arial; margin: 40px; text-align: center;">
                    <h1>🏆 RecApp Premium</h1>
                    <p>Premium Insurance Document Analyzer is running!</p>
                    <p>Frontend interface not found. Please ensure static/index.html exists.</p>
                    <p>Access API documentation at <a href="/docs">/docs</a></p>
                </body>
            </html>
            """,
            status_code=200
        )

@app.get("/health")
async def health_check():
    """Enhanced health check endpoint."""
    return {
        "status": "healthy",
        "service": "RecApp Premium",
        "version": "2.0.0-Premium",
        "timestamp": datetime.now().isoformat(),
        "features": {
            "document_upload": True,
            "supported_formats": list(DocumentProcessor.SUPPORTED_FORMATS),
            "max_file_size_mb": DocumentProcessor.MAX_FILE_SIZE // 1024 // 1024,
            "ai_orchestration": True,
            "knowledge_base": True
        }
    }

@app.post("/analyze", response_model=DocumentAnalysisResponse)
async def analyze_document(file: UploadFile = File(...)):
    """
    Premium document analysis endpoint with file upload capabilities.
    
    This endpoint:
    1. Accepts document uploads (PDF, DOCX, TXT)
    2. Extracts text content from the document
    3. Routes the intent using AI (REPORTE_SINIESTRO, CONSULTA_POLIZA, or OTRO)
    4. Executes the appropriate specialized AI agent
    5. Returns comprehensive analysis results
    """
    monitor = get_monitor()
    request_id = str(uuid.uuid4())
    
    try:
        # Start monitoring
        start_time = monitor.log_request_start(request_id, 0, Path(file.filename).suffix.lower())
        
        # Generate request tracking info
        timestamp = datetime.now().isoformat()
        
        logger.info("=" * 50)
        logger.info(f"📥 NEW DOCUMENT ANALYSIS REQUEST")
        logger.info(f"🆔 Request ID: {request_id[:8]}...")
        logger.info(f"📄 Filename: {file.filename}")
        logger.info(f"📊 Content Type: {file.content_type}")
        logger.info(f"⏰ Timestamp: {timestamp}")
        logger.info("=" * 50)
        
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        # Extract text from document
        logger.info("🔍 Extracting text from document...")
        extracted_text = await DocumentProcessor.extract_text_from_file(file)
        
        text_length = len(extracted_text)
        file_extension = Path(file.filename).suffix.lower()
        
        logger.info(f"✅ Text extraction successful: {text_length} characters extracted")
        logger.info(f"📝 Preview: {extracted_text[:200]}...")
        
        # Validate extracted content
        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No text content could be extracted from the document"
            )
        
        # Analyze document with AI Orchestrator
        logger.info("🧠 Analyzing document with AI Orchestrator...")
        orchestrator = get_orchestrator()
        analysis_result = orchestrator.analyze_request(extracted_text)
        
        # Create comprehensive response
        response = DocumentAnalysisResponse(
            success=analysis_result["success"],
            request_id=request_id,
            timestamp=timestamp,
            filename=file.filename,
            file_type=file_extension,
            text_length=text_length,
            intent_classification=analysis_result["intent_classification"],
            agent_response=analysis_result["agent_response"],
            error=analysis_result.get("error")
        )
        
        # Log results
        intent = analysis_result["intent_classification"]["intent"]
        confidence = analysis_result["intent_classification"]["confidence"]
        logger.info(f"🎯 Intent Classification: {intent} (confidence: {confidence:.2f})")
        logger.info(f"✅ Document analysis completed successfully!")
        logger.info("=" * 50)
        
        # Log successful completion
        monitor.log_request_end(
            request_id, start_time, text_length, file_extension, intent, True
        )
        
        return response
        
    except HTTPException as he:
        # Log HTTP exception
        monitor.log_request_end(
            request_id, start_time, 0, Path(file.filename).suffix.lower() if file.filename else "", "", False, str(he.detail)
        )
        raise
    except Exception as e:
        logger.error(f"❌ Critical error in document analysis: {str(e)}")
        logger.error("=" * 50)
        # Log critical error
        monitor.log_request_end(
            request_id, start_time, 0, Path(file.filename).suffix.lower() if file.filename else "", "", False, str(e)
        )
        raise HTTPException(
            status_code=500,
            detail=f"Critical error during document analysis: {str(e)}"
        )

@app.get("/supported-formats")
async def get_supported_formats():
    """Get information about supported document formats."""
    return {
        "supported_formats": list(DocumentProcessor.SUPPORTED_FORMATS),
        "max_file_size_mb": DocumentProcessor.MAX_FILE_SIZE // 1024 // 1024,
        "descriptions": {
            ".txt": "Plain text files with UTF-8, Latin-1, or CP1252 encoding",
            ".pdf": "PDF documents with extractable text content",
            ".docx": "Microsoft Word documents (2007+)"
        }
    }

@app.get("/health/status")
async def get_health_status():
    """Production health monitoring endpoint with comprehensive system metrics."""
    monitor = get_monitor()
    return monitor.get_health_status()

@app.get("/analytics")
async def get_analytics():
    """Analytics endpoint for system usage metrics and performance data."""
    monitor = get_monitor()
    return monitor.get_analytics_summary()

@app.post("/metrics/export")
async def export_metrics():
    """Export comprehensive metrics data to JSON file."""
    monitor = get_monitor()
    export_path = monitor.export_metrics()
    return {
        "success": True,
        "message": "Metrics exported successfully",
        "export_path": export_path,
        "timestamp": datetime.now().isoformat()
    }

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled errors."""
    logger.error(f"❌ Unhandled error in {request.method} {request.url.path}: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error. Please check the logs for more details.",
            "timestamp": datetime.now().isoformat()
        }
    )

if __name__ == "__main__":
    import sys
    import socket
    
    def find_free_port(start_port=8002):
        """Find the first available port starting from start_port"""
        for port in range(start_port, start_port + 100):  # Try up to 100 ports
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.bind(('localhost', port))
                    return port
            except OSError:
                continue
        raise RuntimeError(f"No free port found starting from {start_port}")
    
    # Get port from command line argument or find free port
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
            logger.info(f"🔌 Using port specified via command line: {port}")
        except ValueError:
            logger.error("❌ Invalid port number provided, finding free port...")
            port = find_free_port()
    else:
        port = find_free_port()
        logger.info(f"🔍 Auto-selected free port: {port}")
    
    # Verify the selected port is actually free
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('localhost', port))
    except OSError:
        logger.warning(f"⚠️ Port {port} is busy, finding alternative...")
        port = find_free_port(port + 1)
        logger.info(f"🔄 Using alternative port: {port}")
    
    logger.info("=" * 60)
    logger.info(f"🚀 Starting RecApp Premium on port {port}")
    logger.info(f"🌐 Access at: http://localhost:{port}")
    logger.info(f"📚 API docs at: http://localhost:{port}/docs")
    logger.info("=" * 60)
    
    # Production-ready server configuration
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=False,  # Disabled for production
        log_level="info",
        access_log=True
    )