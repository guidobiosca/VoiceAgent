import asyncio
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
