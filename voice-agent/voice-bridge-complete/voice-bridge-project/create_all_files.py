#!/usr/bin/env python3
"""Script para crear todos los archivos del proyecto"""

import os

def write_file(path, content):
    """Escribir archivo y crear directorios si es necesario"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✓ Created: {path}")

# ==================== SERVICES ====================

write_file('app/services/twilio_handler.py', '''import asyncio
import json
import base64
import audioop
from fastapi import WebSocket
import logging

from app.core.metrics import metrics

logger = logging.getLogger(__name__)

class TwilioMediaStreamHandler:
    """Maneja el WebSocket de Twilio Media Streams"""
    
    def __init__(self, websocket: WebSocket):
        self.websocket = websocket
        self.stream_sid = None
        self.call_sid = None
        self.is_agent_speaking = False
        
    async def handle_stream(self):
        """Bucle principal del stream"""
        logger.info("Starting media stream handler")
        
        async for message in self.websocket.iter_text():
            try:
                data = json.loads(message)
                event = data.get('event')
                
                if event == 'start':
                    await self._handle_start(data)
                elif event == 'media':
                    await self._handle_media(data)
                elif event == 'stop':
                    await self._handle_stop(data)
                    break
                    
            except Exception as e:
                logger.error(f"Error handling message: {e}", exc_info=True)
                metrics.stream_errors.inc()
    
    async def _handle_start(self, data):
        """Inicialización del stream"""
        self.stream_sid = data['streamSid']
        self.call_sid = data['start']['callSid']
        logger.info(f"Stream started: {self.stream_sid}")
        metrics.calls_started.inc()
        
        # Saludo inicial
        await self._speak("Hola, sistema de traslados. ¿Desde dónde necesitas el traslado?")
    
    async def _handle_media(self, data):
        """Procesar audio entrante"""
        payload = data['media']['payload']
        # TODO: Implementar procesamiento de audio con Realtime API
        pass
    
    async def _speak(self, text: str):
        """Generar y enviar TTS"""
        # TODO: Implementar con ElevenLabs
        logger.info(f"Agent speaking: {text}")
    
    async def _handle_stop(self, data):
        """Finalizar stream"""
        logger.info(f"Stream stopped: {self.stream_sid}")
        metrics.calls_ended.inc()
    
    async def cleanup(self):
        """Limpieza de recursos"""
        pass
''')

write_file('app/services/realtime_client.py', '''import asyncio
import json
import logging

logger = logging.getLogger(__name__)

class RealtimeClient:
    """Cliente para OpenAI Realtime API"""
    
    def __init__(self):
        self.ws = None
    
    async def connect(self):
        """Conectar al servicio Realtime"""
        # TODO: Implementar conexión WebSocket a OpenAI
        pass
    
    async def process_audio(self, audio_data: bytes, context: dict) -> dict:
        """Procesar audio y obtener respuesta"""
        # TODO: Implementar procesamiento con Realtime API
        return {
            "transcription": None,
            "agent_response": None,
            "slots": {},
            "tool_call": None
        }
    
    async def close(self):
        """Cerrar conexión"""
        if self.ws:
            await self.ws.close()
''')

write_file('app/services/elevenlabs_client.py', '''import asyncio
from typing import AsyncGenerator
import logging

logger = logging.getLogger(__name__)

class ElevenLabsClient:
    """Cliente para ElevenLabs TTS streaming"""
    
    def __init__(self):
        self.client = None
    
    async def stream_speech(self, text: str) -> AsyncGenerator[bytes, None]:
        """Stream de audio en tiempo real"""
        # TODO: Implementar con ElevenLabs API
        logger.info(f"Generating TTS for: {text}")
        yield b''  # Placeholder
    
    async def stop_current(self):
        """Detener generación actual"""
        pass
    
    async def close(self):
        """Cerrar cliente"""
        pass
''')

write_file('app/services/api_client.py', '''import aiohttp
import asyncio
import uuid
from typing import Dict
import logging

from app.models.slots import TransferSlots, APITransferRequest
from app.core.config import settings
from app.core.metrics import metrics

logger = logging.getLogger(__name__)

async def submit_transfer_task(slots: TransferSlots) -> Dict:
    """Enviar ficha completa a la API del cliente"""
    
    api_request = APITransferRequest(
        idempotency_key=str(uuid.uuid4()),
        origin_location=slots.origin,
        destination_location=slots.destination,
        patient_identifier=slots.patient_mrn or slots.patient_name,
        priority_level=slots.priority.value,
        transport_requirements=slots.requirements,
        requested_time="ASAP" if slots.time_window_asap else None,
        notes=slots.notes,
        metadata={
            "trace_id": slots.trace_id,
            "conversation_id": slots.conversation_id,
            "timestamp": slots.timestamp.isoformat()
        }
    )
    
    max_retries = 3
    backoff = [1, 2, 4]
    
    async with aiohttp.ClientSession() as session:
        for attempt in range(max_retries):
            try:
                async with session.post(
                    f"{settings.CLIENT_API_URL}/api/v1/transfers",
                    json=api_request.dict(),
                    headers={
                        "X-Idempotency-Key": api_request.idempotency_key,
                        "Authorization": f"Bearer {settings.CLIENT_API_KEY}"
                    },
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    
                    if response.status in [200, 201]:
                        result = await response.json()
                        logger.info(f"Transfer submitted: {result.get('task_id')}")
                        metrics.api_success.inc()
                        return result
                    
                    if attempt == max_retries - 1:
                        metrics.api_errors.labels(status=response.status).inc()
                        raise Exception(f"API returned {response.status}")
                    
                    await asyncio.sleep(backoff[attempt])
            
            except Exception as e:
                logger.error(f"Error submitting transfer: {e}")
                if attempt == max_retries - 1:
                    raise
                await asyncio.sleep(backoff[attempt])
''')

write_file('app/services/state_manager.py', '''import asyncio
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
''')

# ==================== UTILS ====================

write_file('app/utils/lexicon.py', '''import yaml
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
''')

write_file('app/utils/normalization.py', '''import re
from typing import Optional
from datetime import time

def normalize_mrn(raw_mrn: str) -> Optional[str]:
    """Normalizar Medical Record Number"""
    digits = re.sub(r'\\D', '', raw_mrn)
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
    
    time_pattern = r'(\\d{1,2}):(\\d{2})'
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
    cleaned = re.sub(r'\\s+', ' ', raw_notes.strip())
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length] + "..."
    return cleaned
''')

write_file('app/utils/validation.py', '''from typing import Dict, List, Optional, Tuple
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
''')

# ==================== TESTS ====================

write_file('tests/test_validation.py', '''import pytest
from app.utils.validation import SlotValidator
from app.models.enums import Priority

def test_validate_priority():
    """Test priority validation"""
    is_valid, error = SlotValidator.validate_slot_value("priority", "STAT")
    assert is_valid is True
    assert error is None

def test_validate_mrn():
    """Test MRN validation"""
    is_valid, _ = SlotValidator.validate_slot_value("patient_mrn", "123456")
    assert is_valid is True
    
    is_valid, error = SlotValidator.validate_slot_value("patient_mrn", "ABC123")
    assert is_valid is False

def test_calculate_completeness():
    """Test completeness calculation"""
    slots = {
        "origin": "UCI",
        "destination": "RX",
        "priority": "STAT",
        "patient_mrn": "123456"
    }
    completeness = SlotValidator.calculate_completeness(slots)
    assert completeness > 0
''')

write_file('tests/test_normalization.py', '''import pytest
from app.utils.normalization import normalize_mrn, normalize_patient_name

def test_normalize_mrn():
    """Test MRN normalization"""
    assert normalize_mrn("12 34 56") == "123456"
    assert normalize_mrn("MRN-123456") == "123456"
    assert normalize_mrn("123") is None

def test_normalize_patient_name():
    """Test name normalization"""
    assert normalize_patient_name("juan garcía") == "Juan García"
    assert normalize_patient_name("MARÍA") == "María"
''')

write_file('tests/test_lexicon.py', '''import pytest
from app.utils.lexicon import LexiconAdapter

@pytest.fixture
def lexicon():
    return LexiconAdapter()

def test_normalize_location(lexicon):
    """Test location normalization"""
    result = lexicon.normalize_location("uci")
    assert "UCI" in result

def test_normalize_priority(lexicon):
    """Test priority normalization"""
    assert lexicon.normalize_priority("urgente") == "URGENTE"
    assert lexicon.normalize_priority("stat") == "STAT"
''')

print("\\n✅ All project files created successfully!")
print("\\n📦 Project structure:")
print("   ├── app/")
print("   │   ├── core/")
print("   │   ├── models/")
print("   │   ├── services/")
print("   │   ├── utils/")
print("   │   └── dictionaries/")
print("   ├── tests/")
print("   └── configuration files")

