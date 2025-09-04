"""
Production Configuration and Optimizations for RecApp Premium
"""

import os
from typing import Dict, Any
from pathlib import Path

class RecAppConfig:
    """Production configuration settings"""
    
    # Application Settings
    APP_NAME = "RecApp Premium"
    APP_VERSION = "2.0.0"
    APP_DESCRIPTION = "AI-powered premium system for analyzing insurance documents"
    
    # Server Configuration
    HOST = "0.0.0.0"
    PORT = 8002  # Default port, auto-detects if busy
    WORKERS = 1  # For single-instance deployment
    
    # File Processing Limits
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    SUPPORTED_FORMATS = {'.txt', '.pdf', '.docx'}
    
    # AI Configuration
    MAX_COMPLETION_TOKENS = 190000  # Leverage GPT-5-mini's massive context window
    DEFAULT_TEMPERATURE = 0.3
    REQUEST_TIMEOUT = 300  # 5 minutes for complex documents
    
    # ChromaDB Configuration
    CHROMA_PERSIST_DIR = "./chroma_db"
    CHROMA_COLLECTION_NAME = "polizas"
    
    # Performance Optimizations
    ENABLE_GZIP_COMPRESSION = True
    STATIC_FILE_MAX_AGE = 3600  # 1 hour cache for static files
    
    # Security
    ALLOWED_HOSTS = ["*"]  # Configure properly in production
    CORS_ORIGINS = ["*"]  # Configure properly in production
    
    # Logging
    LOG_LEVEL = "INFO"
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    ENABLE_ACCESS_LOG = True
    
    @classmethod
    def get_azure_config(cls) -> Dict[str, Any]:
        """Get Azure OpenAI configuration from environment"""
        return {
            "endpoint": os.getenv("AZURE_OPENAI_ENDPOINT"),
            "api_key": os.getenv("AZURE_OPENAI_API_KEY"),
            "api_version": os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview"),
            "deployment_name": os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-5-mini")
        }
    
    @classmethod
    def validate_environment(cls) -> Dict[str, bool]:
        """Validate required environment variables"""
        azure_config = cls.get_azure_config()
        return {
            "azure_endpoint_configured": bool(azure_config["endpoint"]),
            "azure_api_key_configured": bool(azure_config["api_key"]),
            "knowledge_base_exists": Path("knowledge_base/poliza_ejemplo.txt").exists(),
            "static_files_exist": Path("static/index.html").exists()
        }

# Production optimizations
PRODUCTION_OPTIMIZATIONS = {
    "uvicorn_settings": {
        "host": RecAppConfig.HOST,
        "port": RecAppConfig.PORT,
        "workers": RecAppConfig.WORKERS,
        "access_log": RecAppConfig.ENABLE_ACCESS_LOG,
        "log_level": RecAppConfig.LOG_LEVEL.lower(),
        "reload": False,  # Disabled in production
        "loop": "uvloop",  # Use uvloop for better performance (Linux only)
    },
    "fastapi_settings": {
        "title": RecAppConfig.APP_NAME,
        "description": RecAppConfig.APP_DESCRIPTION,
        "version": RecAppConfig.APP_VERSION,
        "docs_url": "/docs",  # Keep docs enabled for API testing
        "redoc_url": "/redoc",
        "openapi_url": "/openapi.json",
    }
}

# Memory optimization settings
MEMORY_OPTIMIZATIONS = {
    "gc_threshold": (700, 10, 10),  # Aggressive garbage collection
    "max_workers": 2,  # Limit thread pool size
    "chunk_size": 8192,  # File reading chunk size
}