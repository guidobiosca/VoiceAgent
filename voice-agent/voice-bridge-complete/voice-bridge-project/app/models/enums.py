from enum import Enum

class Priority(str, Enum):
    """Prioridades de traslado"""
    STAT = "STAT"
    URGENT = "URGENTE"
    SCHEDULED = "PROGRAMADO"

class Modality(str, Enum):
    """Modalidades de destino"""
    RX = "RX"
    CT = "TC"
    MRI = "RM"
    ULTRASOUND = "ECO"
    OR = "QUIROFANO"
    ICU = "UCI"
    WARD = "PLANTA"

class TransportRequirement(str, Enum):
    """Requisitos de transporte"""
    WHEELCHAIR = "silla"
    STRETCHER = "camilla"
    OXYGEN = "oxigeno"
    IV = "suero"
    SECURITY = "seguridad"
    TWO_PORTERS = "dos_celadores"

class SlotName(str, Enum):
    """Nombres de slots"""
    ORIGIN = "origin"
    DESTINATION = "destination"
    PATIENT_MRN = "patient_mrn"
    PATIENT_NAME = "patient_name"
    PRIORITY = "priority"
    REQUIREMENTS = "requirements"
    TIME_WINDOW = "time_window"
    NOTES = "notes"

class ConversationState(str, Enum):
    """Estados de la conversación"""
    STARTED = "started"
    COLLECTING = "collecting"
    CONFIRMING = "confirming"
    SUBMITTING = "submitting"
    COMPLETED = "completed"
    FAILED = "failed"
