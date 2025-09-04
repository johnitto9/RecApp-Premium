# RecApp Premium - Deployment Guide

## 🏆 System Overview

**RecApp Premium** is an AI-powered insurance document analyzer that processes PDF, DOCX, and TXT files using Azure OpenAI GPT-5-mini with intelligent intent routing and RAG (Retrieval-Augmented Generation) capabilities.

## 📋 System Requirements

### Hardware Requirements (Minimum)
- **CPU:** 2 cores, 2.0 GHz
- **RAM:** 4 GB (8 GB recommended for optimal performance)
- **Storage:** 2 GB free space
- **Network:** Stable internet connection for Azure OpenAI API calls

### Hardware Requirements (Recommended)
- **CPU:** 4+ cores, 3.0+ GHz
- **RAM:** 8+ GB
- **Storage:** 5+ GB SSD
- **Network:** High-speed internet (10+ Mbps)

### Software Requirements
- **OS:** Windows 10/11, Linux, or macOS
- **Python:** 3.8+ (3.11 recommended)
- **Git:** For repository management (optional)

## ⚙️ Environment Configuration

### 1. Azure OpenAI Setup

Create an `.env` file in the project root with your Azure OpenAI credentials:

```env
AZURE_OPENAI_ENDPOINT=https://your-resource-name.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_API_VERSION=2024-12-01-preview
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-5-mini
```

### 2. Environment Variable Details

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `AZURE_OPENAI_ENDPOINT` | Your Azure OpenAI resource endpoint | Yes | None |
| `AZURE_OPENAI_API_KEY` | Your Azure OpenAI API key | Yes | None |
| `AZURE_OPENAI_API_VERSION` | API version | No | `2024-12-01-preview` |
| `AZURE_OPENAI_DEPLOYMENT_NAME` | GPT model deployment name | No | `gpt-5-mini` |

## 🚀 Automated Deployment (Windows)

### Quick Start
1. Download/clone RecApp to `C:\Users\[username]\Downloads\recanalyzer\recapp\`
2. Create `.env` file with Azure credentials
3. Double-click `start.bat`
4. Access the application at `http://localhost:8000`

### What start.bat Does
- Checks for Python installation
- Creates/activates virtual environment
- Installs all dependencies
- Initializes knowledge base
- Starts the FastAPI server with optimizations

## 🔧 Manual Deployment

### 1. Environment Setup
```bash
# Create virtual environment
python -m venv recapp_env

# Activate virtual environment
# Windows:
recapp_env\Scripts\activate
# Linux/macOS:
source recapp_env/bin/activate

# Upgrade pip
python -m pip install --upgrade pip
```

### 2. Install Dependencies
```bash
# Install all required packages
pip install -r requirements.txt

# Verify critical installations
python -c "import openai, chromadb, sentence_transformers; print('All dependencies installed successfully')"
```

### 3. Initialize Knowledge Base
```bash
# The knowledge base will be automatically initialized on first startup
# Manual initialization (optional):
python -c "from core.knowledge import initialize_vector_db; initialize_vector_db()"
```

### 4. Start the Server
```bash
# Development server
python main.py

# Production server with Uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 1
```

## 🌐 System Architecture

### File Structure
```
recapp/
├── main.py                    # FastAPI server and endpoints
├── core/
│   ├── __init__.py
│   ├── ai_orchestrator.py     # AI routing and agents
│   └── knowledge.py           # RAG system with ChromaDB
├── static/
│   ├── index.html             # Premium web interface
│   └── script.js              # Frontend JavaScript
├── test_documents/            # Sample documents for testing
├── knowledge_base/
│   └── poliza_ejemplo.txt     # Knowledge base content
├── monitoring.py              # Production monitoring system
├── config.py                  # System configuration
├── requirements.txt           # Python dependencies
├── start.bat                  # Automated startup script
├── .env                       # Environment variables
└── DEPLOYMENT.md             # This file
```

### System Components
1. **Document Processor:** Handles PDF, DOCX, TXT file extraction
2. **AI Orchestrator:** Intent classification and specialized agents
3. **RAG System:** ChromaDB + sentence-transformers embeddings
4. **Monitoring System:** Performance tracking and health monitoring
5. **Premium UI:** Drag-and-drop interface with Tailwind CSS

## 📊 API Endpoints

### Core Endpoints
- `GET /` - Premium web interface
- `POST /analyze` - Document analysis endpoint
- `GET /health` - Basic health check
- `GET /docs` - Interactive API documentation

### Monitoring Endpoints
- `GET /health/status` - Comprehensive system metrics
- `GET /analytics` - Usage analytics and performance data
- `POST /metrics/export` - Export metrics to JSON

### Utility Endpoints
- `GET /supported-formats` - Supported document formats info

## 🔍 Testing the System

### 1. Health Check
```bash
curl http://localhost:8000/health
```

### 2. Test Document Analysis
Upload one of the sample documents from `test_documents/`:
- `reclamo_siniestro.txt` - Will be classified as REPORTE_SINIESTRO
- `consulta_poliza.txt` - Will be classified as CONSULTA_POLIZA
- `consulta_general.txt` - Will be classified as OTRO

### 3. API Documentation
Visit `http://localhost:8000/docs` for interactive API testing

## ⚡ Performance Optimization

### Configuration Settings
- **Max Context Window:** 190,000 tokens (leveraging GPT-5-mini's 400k capacity)
- **Request Timeout:** 300 seconds (5 minutes)
- **File Size Limit:** 10 MB per document
- **Supported Formats:** PDF, DOCX, TXT

### Memory Optimization
- Garbage collection tuning: `(700, 10, 10)`
- Thread pool limit: 2 workers
- File reading chunk size: 8KB

### Caching Strategy
- ChromaDB: Persistent local vector database
- Static files: 1-hour browser cache
- Embeddings: Cached in memory during session

## 📈 Monitoring and Logging

### Log Files Location
- **Application logs:** `logs/recapp_YYYYMMDD.log`
- **Access logs:** Console and file output
- **Error logs:** Integrated with application logs

### Metrics Tracking
- **System Metrics:** CPU, memory, disk usage
- **Request Metrics:** Processing time, success rates, file types
- **Intent Distribution:** Classification patterns over time

### Health Monitoring
- Automatic system health assessment
- Performance degradation alerts
- Request success rate tracking

## 🛡️ Security Considerations

### Environment Security
- Store Azure API keys in `.env` file (never in code)
- Use environment variables for all sensitive data
- Keep `.env` file out of version control

### File Upload Security
- File type validation based on extensions
- File size limits (10 MB maximum)
- Temporary file cleanup after processing
- Content validation before processing

### API Security
- Input validation on all endpoints
- Error message sanitization
- Request size limits
- CORS configuration (configure for production)

## 🚨 Troubleshooting

### Common Issues

#### 1. Azure OpenAI Connection Failed
**Symptoms:** "Failed to initialize AI Orchestrator" error
**Solutions:**
- Verify `.env` file exists and contains correct Azure credentials
- Check Azure OpenAI endpoint URL format
- Ensure API key has proper permissions
- Verify deployment name matches Azure configuration

#### 2. Dependencies Installation Failed
**Symptoms:** Package installation errors
**Solutions:**
```bash
# Update pip first
python -m pip install --upgrade pip

# Install with verbose output
pip install -r requirements.txt -v

# For Windows users with build tool issues:
pip install --upgrade setuptools wheel
```

#### 3. Port Already in Use
**Symptoms:** "Port 8000 is already in use" error
**Solutions:**
```bash
# Find and kill process using port 8000 (Windows)
netstat -ano | findstr :8000
taskkill /PID [process-id] /F

# Use different port
uvicorn main:app --port 8001
```

#### 4. ChromaDB Initialization Failed
**Symptoms:** Knowledge base warnings during startup
**Solutions:**
- Ensure `knowledge_base/poliza_ejemplo.txt` exists
- Check file permissions
- Clear ChromaDB cache: delete `./chroma_db` folder

#### 5. High Memory Usage
**Symptoms:** System slow performance, high RAM usage
**Solutions:**
- Restart the application periodically
- Monitor via `/health/status` endpoint
- Reduce `MAX_COMPLETION_TOKENS` in config if needed
- Close unnecessary applications

### Debug Mode
Enable debug logging by setting environment variable:
```bash
export LOG_LEVEL=DEBUG  # Linux/macOS
set LOG_LEVEL=DEBUG     # Windows
```

## 📞 Support and Maintenance

### Performance Monitoring
- Regular check of `/health/status` endpoint
- Monitor log files for errors and warnings
- Track memory usage and processing times
- Export metrics periodically via `/metrics/export`

### Routine Maintenance
- **Daily:** Check system health status
- **Weekly:** Review analytics and performance trends
- **Monthly:** Update dependencies if needed
- **Quarterly:** Review and update Azure API keys

### Scaling Considerations
- **Horizontal scaling:** Deploy multiple instances behind load balancer
- **Vertical scaling:** Increase server resources (CPU/RAM)
- **Database scaling:** Consider external vector database for large datasets
- **CDN:** Use CDN for static files in production

## 🎯 Production Deployment Tips

### 1. Production Environment
- Use production-grade web server (Nginx + Uvicorn)
- Configure proper CORS settings
- Set up SSL/TLS certificates
- Use environment-specific configuration files

### 2. Monitoring in Production
- Set up external monitoring (e.g., New Relic, DataDog)
- Configure log aggregation
- Set up alerting for system failures
- Monitor Azure OpenAI quota and usage

### 3. Backup Strategy
- Backup ChromaDB data directory
- Backup configuration files
- Backup custom knowledge base documents
- Version control for code changes

---

**RecApp Premium v2.0.0** - AI-Powered Insurance Document Analysis System