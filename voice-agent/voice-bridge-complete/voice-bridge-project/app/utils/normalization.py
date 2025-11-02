import re
from typing import Optional
from datetime import time

def normalize_mrn(raw_mrn: str) -> Optional[str]:
    """Normalizar Medical Record Number"""
    digits = re.sub(r'\D', '', raw_mrn)
    if 6 <= len(digits) <= 10:
        return digits
    return None

def normalize_patient_name(raw_name: str) -> str:
    """Normalizar nombre de paciente"""
    parts = raw_name.strip().split()
    return ' '.join(part.capitalize() for part in parts)

def parse_time_expression(raw_time: str) -> Optional[dict]:
    """Parsear expresión temporal"""
    raw_lower = raw_time.lower().strip()
    
    if any(word in raw_lower for word in ['asap', 'inmediato', 'ya']):
        return {"type": "asap", "value": True}
    
    time_pattern = r'(\d{1,2}):(\d{2})'
    match = re.search(time_pattern, raw_time)
    if match:
        hour, minute = int(match.group(1)), int(match.group(2))
        return {
            "type": "at",
            "time": time(hour, minute).isoformat()
        }
    
    return None

def clean_notes(raw_notes: str, max_length: int = 500) -> str:
    """Limpiar notas"""
    cleaned = re.sub(r'\s+', ' ', raw_notes.strip())
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length] + "..."
    return cleaned
