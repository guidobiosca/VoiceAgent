import asyncio
from typing import Dict, Optional
from datetime import datetime
import json
import logging

logger = logging.getLogger(__name__)

class ConversationStateManager:
    """Gestiona el estado de cada conversación"""
    
    def __init__(self):
        self.current_call_sid = None
        self.state = {}
    
    async def start_conversation(self, call_sid: str):
        """Iniciar nueva conversación"""
        self.current_call_sid = call_sid
        self.state = {
            "call_sid": call_sid,
            "started_at": datetime.utcnow().isoformat(),
            "slots": {},
            "reprompt_count": 0,
            "turn_count": 0
        }
    
    async def update_slots(self, new_slots: Dict):
        """Actualizar slots"""
        self.state["slots"].update(new_slots)
        self.state["turn_count"] += 1
    
    async def get_context(self) -> Dict:
        """Obtener contexto actual"""
        return {
            "current_slots": self.state.get("slots", {}),
            "turn_count": self.state.get("turn_count", 0)
        }
    
    async def get_completed_slots(self):
        """Obtener slots completos"""
        from app.models.slots import TransferSlots
        from app.models.enums import Priority
        
        slots_data = self.state["slots"]
        
        return TransferSlots(
            origin=slots_data["origin"],
            destination=slots_data["destination"],
            patient_mrn=slots_data.get("patient_mrn"),
            priority=Priority(slots_data["priority"]),
            trace_id=self.current_call_sid,
            conversation_id=self.current_call_sid
        )
    
    async def end_conversation(self):
        """Finalizar conversación"""
        logger.info(f"Conversation ended: {self.current_call_sid}")
