from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.enums import Priority, ConversationState

class SlotUpdate(BaseModel):
    """Actualización de un slot"""
    slot_name: str
    slot_value: Any
    confidence: Optional[float] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ConversationMetrics(BaseModel):
    """Métricas de una conversación"""
    trace_id: str
    call_sid: str
    started_at: datetime
    ended_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    turn_count: int = 0
    reprompt_count: int = 0
    barge_in_count: int = 0
    slot_fill_rate: float = 0.0
    average_turn_latency_ms: Optional[float] = None
    status: ConversationState = ConversationState.STARTED

class APIResponse(BaseModel):
    """Respuesta de la API del cliente"""
    task_id: str
    status: str
    message: Optional[str] = None
    created_at: datetime
    metadata: Optional[Dict[str, Any]] = None

class ErrorResponse(BaseModel):
    """Respuesta de error"""
    error_code: str
    error_message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class HealthCheckResponse(BaseModel):
    """Respuesta de health check"""
    status: str
    version: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    services: Dict[str, str] = {}
