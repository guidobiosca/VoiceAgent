import logging
import sys
from pythonjsonlogger import jsonlogger
from app.core.config import settings

def setup_logging():
    """Configurar logging estructurado en JSON"""
    
    # Logger raíz
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))
    
    # Handler para stdout
    handler = logging.StreamHandler(sys.stdout)
    
    # Formato JSON
    formatter = jsonlogger.JsonFormatter(
        '%(asctime)s %(name)s %(levelname)s %(message)s %(trace_id)s %(call_sid)s',
        rename_fields={
            'asctime': 'timestamp',
            'levelname': 'level',
            'name': 'logger'
        }
    )
    
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    
    # Filtros para datos sensibles
    handler.addFilter(SensitiveDataFilter())
    
    return logger


class SensitiveDataFilter(logging.Filter):
    """Filtrar datos sensibles de los logs (GDPR)"""
    
    SENSITIVE_FIELDS = ['patient_name', 'mrn', 'phone', 'ssn']
    
    def filter(self, record):
        """Redactar campos sensibles"""
        if hasattr(record, 'msg') and isinstance(record.msg, dict):
            for field in self.SENSITIVE_FIELDS:
                if field in record.msg:
                    record.msg[field] = '[REDACTED]'
        return True


class TraceContextFilter(logging.Filter):
    """Añadir trace_id a todos los logs"""
    
    def __init__(self, trace_id: str = None, call_sid: str = None):
        super().__init__()
        self.trace_id = trace_id
        self.call_sid = call_sid
    
    def filter(self, record):
        record.trace_id = self.trace_id or 'unknown'
        record.call_sid = self.call_sid or 'unknown'
        return True
