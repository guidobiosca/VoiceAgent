from typing import Dict, List, Optional, Tuple
import logging

from app.models.enums import Priority, TransportRequirement

logger = logging.getLogger(__name__)

class SlotValidator:
    """Validador de slots"""
    
    REQUIRED_SLOTS = ["origin", "destination", "priority"]
    
    @staticmethod
    def validate_slot_value(slot_name: str, slot_value: any) -> Tuple[bool, Optional[str]]:
        """Validar un valor de slot"""
        
        if slot_name in ["origin", "destination"]:
            if not slot_value or len(str(slot_value).strip()) < 2:
                return False, "La ubicación debe tener al menos 2 caracteres"
        
        elif slot_name == "priority":
            try:
                Priority(slot_value)
            except ValueError:
                return False, f"Prioridad inválida: {slot_value}"
        
        elif slot_name == "patient_mrn":
            if slot_value and not str(slot_value).isdigit():
                return False, "El MRN debe contener solo números"
        
        return True, None
    
    @staticmethod
    def validate_complete_slots(slots: Dict) -> Tuple[bool, List[str]]:
        """Validar slots completos"""
        errors = []
        
        for required in SlotValidator.REQUIRED_SLOTS:
            if required not in slots or not slots[required]:
                errors.append(f"Falta slot: {required}")
        
        if not slots.get("patient_mrn") and not slots.get("patient_name"):
            errors.append("Se requiere MRN o nombre")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def calculate_completeness(slots: Dict) -> float:
        """Calcular completitud"""
        all_slots = ["origin", "destination", "patient_mrn", "priority", 
                     "requirements", "notes"]
        filled = sum(1 for slot in all_slots if slots.get(slot))
        return (filled / len(all_slots)) * 100
    
    @staticmethod
    def get_missing_slots(slots: Dict) -> List[str]:
        """Obtener slots faltantes"""
        missing = []
        for required in SlotValidator.REQUIRED_SLOTS:
            if not slots.get(required):
                missing.append(required)
        if not slots.get("patient_mrn") and not slots.get("patient_name"):
            missing.append("patient_identifier")
        return missing
