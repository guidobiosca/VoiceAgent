import aiohttp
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
