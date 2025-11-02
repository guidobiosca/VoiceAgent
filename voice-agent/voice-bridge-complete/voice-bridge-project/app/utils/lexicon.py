import yaml
from pathlib import Path
from typing import Dict, Optional, List
import logging

logger = logging.getLogger(__name__)

class LexiconAdapter:
    """Adaptador para diccionarios léxicos"""
    
    def __init__(self, hospital_id: str = "default"):
        self.hospital_id = hospital_id
        self.dictionaries_path = Path(__file__).parent.parent / "dictionaries"
        self.locations = self._load_yaml("locations.yaml")
        self.acronyms = self._load_yaml("acronyms.yaml")
    
    def _load_yaml(self, filename: str) -> Dict:
        """Cargar archivo YAML"""
        filepath = self.dictionaries_path / filename
        try:
            if filepath.exists():
                with open(filepath, 'r', encoding='utf-8') as f:
                    return yaml.safe_load(f) or {}
            return {}
        except Exception as e:
            logger.error(f"Error loading {filename}: {e}")
            return {}
    
    def normalize_location(self, raw_location: str) -> Optional[str]:
        """Normalizar ubicación"""
        raw_lower = raw_location.lower().strip()
        aliases = self.locations.get("aliases", {})
        return aliases.get(raw_lower, raw_location.title())
    
    def normalize_modality(self, raw_modality: str) -> Optional[str]:
        """Normalizar modalidad"""
        raw_lower = raw_modality.lower().strip()
        modalities = self.acronyms.get("modalities", {})
        return modalities.get(raw_lower, raw_modality.upper())
    
    def normalize_priority(self, raw_priority: str) -> str:
        """Normalizar prioridad"""
        priority_map = {
            "stat": "STAT",
            "urgente": "URGENTE",
            "normal": "PROGRAMADO",
            "programado": "PROGRAMADO"
        }
        return priority_map.get(raw_priority.lower().strip(), "PROGRAMADO")
