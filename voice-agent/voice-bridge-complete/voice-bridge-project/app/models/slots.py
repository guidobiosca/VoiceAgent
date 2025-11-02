from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from app.models.enums import Priority, TransportRequirement

class TransferSlots(BaseModel):
    """Slots para la ficha completa de traslado"""
    
    # Slots obligatorios
    origin: str = Field(..., description="Ubicación origen (edificio/planta/sala)")
    destination: str = Field(..., description="Destino del traslado")
    patient_mrn: Optional[str] = Field(None, description="Medical Record Number")
    patient_name: Optional[str] = Field(None, description="Nombre del paciente")
    priority: Priority = Field(..., description="Prioridad del traslado")
    
    # Slots opcionales
    requirements: List[str] = Field(
        default_factory=list,
        description="Requisitos: silla, camilla, O2, suero, seguridad, dos_celadores"
    )
    time_window_start: Optional[datetime] = None
    time_window_end: Optional[datetime] = None
    time_window_asap: bool = False
    notes: Optional[str] = Field(None, max_length=500)
    
    # Metadata
    trace_id: str
    conversation_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    @validator('patient_mrn', 'patient_name')
    def at_least_one_patient_id(cls, v, values):
        """Debe haber MRN o nombre"""
        if not v and not values.get('patient_mrn') and not values.get('patient_name'):
            raise ValueError("Se requiere MRN o nombre del paciente")
        return v
    
    @validator('requirements')
    def validate_requirements(cls, v):
        valid = {'silla', 'camilla', 'oxigeno', 'suero', 'seguridad', 'dos_celadores'}
        for req in v:
            if req.lower() not in valid:
                raise ValueError(f"Requisito inválido: {req}")
        return v

class APITransferRequest(BaseModel):
    """Formato para POST a la API del cliente"""
    
    task_id: Optional[str] = None
    idempotency_key: str
    origin_location: str
    destination_location: str
    patient_identifier: str
    priority_level: str
    transport_requirements: List[str]
    requested_time: Optional[str] = None
    notes: Optional[str] = None
    metadata: dict
    
    class Config:
        json_schema_extra = {
            "example": {
                "idempotency_key": "uuid-here",
                "origin_location": "UCI_HELIOS_P8",
                "destination_location": "RX_PRINCIPAL_S1",
                "patient_identifier": "MRN123456",
                "priority_level": "STAT",
                "transport_requirements": ["camilla", "oxigeno"],
                "requested_time": "ASAP",
                "notes": "Paciente sedado",
                "metadata": {
                    "trace_id": "trace-123",
                    "conversation_duration": 45.2
                }
            }
        }
