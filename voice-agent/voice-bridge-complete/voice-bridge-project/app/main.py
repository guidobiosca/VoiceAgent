from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
import logging

from app.services.twilio_handler import TwilioMediaStreamHandler
from app.core.config import settings
from app.core.logging import setup_logging
from app.core.metrics import metrics

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="Voice Bridge Service", version="1.0.0")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "service": "voice-bridge"
    }

@app.get("/metrics")
async def prometheus_metrics():
    """Prometheus metrics endpoint"""
    return Response(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )

@app.post("/voice/webhook")
async def twilio_voice_webhook():
    """Twilio llama este endpoint cuando entra una llamada"""
    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Connect>
        <Stream url="wss://{settings.HOST}/voice/stream" />
    </Connect>
</Response>"""
    return Response(content=twiml, media_type="application/xml")

@app.websocket("/voice/stream")
async def voice_stream(websocket: WebSocket):
    """WebSocket para Media Streams de Twilio"""
    await websocket.accept()
    handler = TwilioMediaStreamHandler(websocket)
    
    try:
        await handler.handle_stream()
    except WebSocketDisconnect:
        logger.info("Client disconnected")
    except Exception as e:
        logger.error(f"Error in voice stream: {e}", exc_info=True)
        metrics.errors.inc()
    finally:
        await handler.cleanup()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.PORT)
