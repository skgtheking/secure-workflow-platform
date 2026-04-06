import logging
import json
import sys
from app.core.correlation_context import get_correlation_id
from app.core.tenant_context import get_current_tenant

class JSONLogFormatter(logging.Formatter):
    """Custom formatter to output logs as structured JSON."""
    def format(self, record):
        log_record = {
            "level": record.levelname,
            "message": record.getMessage(),
            "correlation_id": get_correlation_id(),
            "tenant_id": get_current_tenant(),
            "logger_name": record.name,
        }
        
        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)
            
        return json.dumps(log_record)

def get_logger(name: str = "app"):
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JSONLogFormatter())
        logger.addHandler(handler)
        
    return logger

logger = get_logger()