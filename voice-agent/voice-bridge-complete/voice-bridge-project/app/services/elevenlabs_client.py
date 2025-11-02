import asyncio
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
