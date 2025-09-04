"""
Production Monitoring and Analytics for RecApp Premium
Tracks system performance, usage metrics, and health status
"""

import time
import psutil
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from pathlib import Path
import json

@dataclass
class SystemMetrics:
    """System performance metrics"""
    timestamp: str
    cpu_percent: float
    memory_percent: float
    disk_usage_percent: float
    active_requests: int
    
@dataclass 
class RequestMetrics:
    """Individual request metrics"""
    request_id: str
    timestamp: str
    processing_time: float
    file_size: int
    file_type: str
    intent_classification: str
    success: bool
    error: Optional[str] = None

class ProductionMonitor:
    """Production monitoring system"""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Initialize metrics storage
        self.system_metrics: List[SystemMetrics] = []
        self.request_metrics: List[RequestMetrics] = []
        self.active_requests = 0
        
        # Setup logging
        self.setup_logging()
        
        # System info
        self.start_time = datetime.now()
        
    def setup_logging(self):
        """Configure production logging"""
        log_file = self.log_dir / f"recapp_{datetime.now().strftime('%Y%m%d')}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger("RecAppMonitor")
        self.logger.info("Production monitoring initialized")
    
    def collect_system_metrics(self) -> SystemMetrics:
        """Collect current system performance metrics"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            metrics = SystemMetrics(
                timestamp=datetime.now().isoformat(),
                cpu_percent=cpu_percent,
                memory_percent=memory.percent,
                disk_usage_percent=disk.percent,
                active_requests=self.active_requests
            )
            
            # Store metrics (keep last 1000 entries)
            self.system_metrics.append(metrics)
            if len(self.system_metrics) > 1000:
                self.system_metrics.pop(0)
                
            return metrics
            
        except Exception as e:
            self.logger.error(f"Error collecting system metrics: {e}")
            return None
    
    def log_request_start(self, request_id: str, file_size: int, file_type: str):
        """Log the start of a request"""
        self.active_requests += 1
        self.logger.info(f"Request started - ID: {request_id[:8]}... Size: {file_size} Type: {file_type}")
        return time.time()
    
    def log_request_end(self, request_id: str, start_time: float, file_size: int, 
                       file_type: str, intent: str, success: bool, error: str = None):
        """Log the completion of a request"""
        self.active_requests = max(0, self.active_requests - 1)
        processing_time = time.time() - start_time
        
        metrics = RequestMetrics(
            request_id=request_id,
            timestamp=datetime.now().isoformat(),
            processing_time=processing_time,
            file_size=file_size,
            file_type=file_type,
            intent_classification=intent,
            success=success,
            error=error
        )
        
        # Store metrics (keep last 10000 entries)
        self.request_metrics.append(metrics)
        if len(self.request_metrics) > 10000:
            self.request_metrics.pop(0)
        
        status = "SUCCESS" if success else "FAILED"
        self.logger.info(f"Request completed - ID: {request_id[:8]}... "
                        f"Time: {processing_time:.2f}s Status: {status} Intent: {intent}")
        
        if error:
            self.logger.error(f"Request error - ID: {request_id[:8]}... Error: {error}")
    
    def get_health_status(self) -> Dict:
        """Get comprehensive system health status"""
        current_metrics = self.collect_system_metrics()
        uptime = datetime.now() - self.start_time
        
        # Calculate request statistics
        recent_requests = [r for r in self.request_metrics 
                          if datetime.fromisoformat(r.timestamp) > datetime.now() - timedelta(hours=1)]
        
        success_rate = (len([r for r in recent_requests if r.success]) / len(recent_requests) * 100) if recent_requests else 100
        
        avg_processing_time = (sum(r.processing_time for r in recent_requests) / len(recent_requests)) if recent_requests else 0
        
        return {
            "status": "healthy" if success_rate > 90 and current_metrics.cpu_percent < 80 else "warning",
            "uptime_seconds": int(uptime.total_seconds()),
            "uptime_human": str(uptime).split('.')[0],
            "system": {
                "cpu_percent": current_metrics.cpu_percent if current_metrics else None,
                "memory_percent": current_metrics.memory_percent if current_metrics else None,
                "disk_usage_percent": current_metrics.disk_usage_percent if current_metrics else None,
                "active_requests": self.active_requests
            },
            "requests": {
                "total_processed": len(self.request_metrics),
                "last_hour_count": len(recent_requests),
                "success_rate_percent": round(success_rate, 2),
                "average_processing_time": round(avg_processing_time, 2)
            }
        }
    
    def get_analytics_summary(self) -> Dict:
        """Get analytics summary for the last 24 hours"""
        cutoff = datetime.now() - timedelta(hours=24)
        recent_requests = [r for r in self.request_metrics 
                          if datetime.fromisoformat(r.timestamp) > cutoff]
        
        if not recent_requests:
            return {"message": "No requests in the last 24 hours"}
        
        # Intent distribution
        intent_counts = {}
        for req in recent_requests:
            intent_counts[req.intent_classification] = intent_counts.get(req.intent_classification, 0) + 1
        
        # File type distribution
        file_type_counts = {}
        for req in recent_requests:
            file_type_counts[req.file_type] = file_type_counts.get(req.file_type, 0) + 1
        
        # Performance metrics
        processing_times = [r.processing_time for r in recent_requests]
        file_sizes = [r.file_size for r in recent_requests]
        
        return {
            "period": "Last 24 hours",
            "total_requests": len(recent_requests),
            "success_count": len([r for r in recent_requests if r.success]),
            "error_count": len([r for r in recent_requests if not r.success]),
            "intent_distribution": intent_counts,
            "file_type_distribution": file_type_counts,
            "performance": {
                "avg_processing_time": round(sum(processing_times) / len(processing_times), 2),
                "max_processing_time": round(max(processing_times), 2),
                "min_processing_time": round(min(processing_times), 2),
                "avg_file_size_mb": round(sum(file_sizes) / len(file_sizes) / 1024 / 1024, 2),
                "max_file_size_mb": round(max(file_sizes) / 1024 / 1024, 2)
            }
        }
    
    def export_metrics(self, filename: Optional[str] = None) -> str:
        """Export metrics to JSON file"""
        if not filename:
            filename = f"metrics_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        export_path = self.log_dir / filename
        
        export_data = {
            "export_timestamp": datetime.now().isoformat(),
            "system_metrics": [asdict(m) for m in self.system_metrics[-100:]],  # Last 100 entries
            "request_metrics": [asdict(m) for m in self.request_metrics[-1000:]],  # Last 1000 entries
            "health_status": self.get_health_status(),
            "analytics_summary": self.get_analytics_summary()
        }
        
        with open(export_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Metrics exported to {export_path}")
        return str(export_path)

# Global monitor instance
monitor = ProductionMonitor()

def get_monitor() -> ProductionMonitor:
    """Get the global monitor instance"""
    return monitor