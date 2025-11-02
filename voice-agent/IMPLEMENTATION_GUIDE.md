# Guía de Implementación - Voice Bridge Service

## 📋 Contenido del Proyecto

Este ZIP contiene la estructura completa del proyecto Voice Bridge Service según la propuesta de MPM Solutions Spain SL.

### Estructura de Archivos

```
voice-bridge-project/
├── app/
│   ├── __init__.py
│   ├── main.py                     # FastAPI application
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py              # Configuración (Settings)
│   │   ├── logging.py             # Logging estructurado JSON
│   │   └── metrics.py             # Métricas Prometheus
│   ├── models/
│   │   ├── __init__.py
│   │   ├── enums.py               # Enumeraciones (Priority, Modality, etc.)
│   │   ├── schemas.py             # Schemas Pydantic
│   │   └── slots.py               # Modelos de slots
│   ├── services/
│   │   ├── __init__.py
│   │   ├── twilio_handler.py      # Handler WebSocket Twilio
│   │   ├── realtime_client.py     # Cliente OpenAI Realtime
│   │   ├── elevenlabs_client.py   # Cliente ElevenLabs TTS
│   │   ├── api_client.py          # Cliente API del cliente
│   │   └── state_manager.py       # Gestión de estado
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── lexicon.py             # Adaptador léxico
│   │   ├── normalization.py       # Normalización de datos
│   │   └── validation.py          # Validación de slots
│   └── dictionaries/
│       ├── locations.yaml         # Ubicaciones del hospital
│       ├── acronyms.yaml          # Acrónimos médicos
│       └── surnames.yaml          # Apellidos comunes
├── tests/
│   ├── __init__.py
│   ├── test_validation.py
│   ├── test_normalization.py
│   └── test_lexicon.py
├── .env.example                   # Variables de entorno ejemplo
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
├── README.md
└── requirements.txt
```

## 🚀 Inicio Rápido

### 1. Descomprimir el proyecto

```bash
unzip voice-bridge-complete.zip
cd voice-bridge-project
```

### 2. Configurar entorno

```bash
# Copiar archivo de ejemplo
cp .env.example .env

# Editar .env con tus credenciales
nano .env
```

**Variables requeridas:**
- `OPENAI_API_KEY`: API key de OpenAI
- `ELEVENLABS_API_KEY`: API key de ElevenLabs
- `ELEVENLABS_VOICE_ID`: ID de la voz en ElevenLabs
- `TWILIO_ACCOUNT_SID`: Account SID de Twilio
- `TWILIO_AUTH_TOKEN`: Auth Token de Twilio
- `CLIENT_API_URL`: URL de la API del cliente (Guido Biosca)
- `CLIENT_API_KEY`: API key del cliente
- `HOST`: Tu dominio público (ej: voice.tudominio.com)

### 3. Instalación Local

```bash
# Crear entorno virtual
python3.11 -m venv venv
source venv/bin/activate  # Linux/Mac
# o
venv\Scripts\activate     # Windows

# Instalar dependencias
pip install -r requirements.txt

# Iniciar Redis (en otra terminal)
docker run -d -p 6379:6379 redis:7-alpine

# Ejecutar aplicación
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Instalación con Docker

```bash
# Construir y ejecutar
docker-compose up --build

# En modo detached
docker-compose up -d

# Ver logs
docker-compose logs -f voice-bridge
```

## 🔧 Configuración de Twilio

### 1. Comprar número de teléfono

1. Ir a Twilio Console → Phone Numbers → Buy a Number
2. Seleccionar país (España: +34)
3. Comprar número con capacidad de voz

### 2. Configurar Webhooks

En la configuración del número:

**Voice Configuration:**
- **A CALL COMES IN**: Webhook
- **URL**: `https://your-domain.com/voice/webhook`
- **HTTP**: POST

**Important:** Tu servidor debe tener:
- Dominio público accesible
- Certificado SSL válido (Twilio requiere HTTPS)
- Puerto 8000 abierto

### 3. Configurar Media Streams

Los Media Streams se configuran automáticamente cuando Twilio llama al webhook.

## 📝 Personalización

### Diccionarios por Hospital

Edita los archivos en `app/dictionaries/`:

**locations.yaml** - Ubicaciones específicas:
```yaml
aliases:
  "tu_ubicacion": "Ubicación Canónica Completa"
  "uci": "UCI Polivalente Planta 8"
```

**acronyms.yaml** - Acrónimos médicos:
```yaml
modalities:
  "tac": "TC"
  "resonancia": "RM"
```

### Prompts del Sistema

Modifica el prompt en `app/services/realtime_client.py`:

```python
def _get_system_prompt(self) -> str:
    return """Eres un asistente telefónico...
    [Personaliza aquí el comportamiento del agente]
    """
```

### Slots Personalizados

Para añadir nuevos slots:

1. Actualizar `app/models/enums.py` (SlotName)
2. Modificar `app/models/slots.py` (TransferSlots)
3. Actualizar validación en `app/utils/validation.py`
4. Modificar prompt en `realtime_client.py`

## 🧪 Testing

```bash
# Ejecutar todos los tests
pytest

# Con coverage
pytest --cov=app --cov-report=html

# Tests específicos
pytest tests/test_validation.py -v

# Solo unit tests
pytest -m unit
```

## 📊 Monitorización

### Métricas Prometheus

Disponibles en: `http://localhost:8000/metrics`

Métricas principales:
- `voice_calls_started_total`
- `voice_turn_latency_milliseconds`
- `transfers_completed_total`
- `client_api_errors_total`

### Logs

Los logs están en formato JSON para fácil parsing:

```json
{
  "timestamp": "2025-10-30T15:00:00Z",
  "level": "INFO",
  "logger": "app.services.twilio_handler",
  "message": "Stream started",
  "trace_id": "call-123",
  "call_sid": "CAxxxx"
}
```

### Health Check

Endpoint: `GET http://localhost:8000/health`

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "service": "voice-bridge"
}
```

## 🔐 Seguridad y GDPR

### Configuración GDPR

- ✅ Audio no se almacena por defecto
- ✅ MRN pseudonimizado en TTS
- ✅ Datos sensibles filtrados en logs
- ✅ TTL de 1 hora en Redis

Para habilitar grabación (si requerido):
```python
# En twilio_handler.py
self.record_audio = True  # Cambiar a True
```

### Cifrado

- TLS en tránsito (requerido por Twilio)
- Variables sensibles en .env (nunca en código)
- Secrets en Docker: usar Docker secrets o variables de entorno

## 🐛 Troubleshooting

### Error: "Connection refused" Redis

```bash
# Verificar Redis running
docker ps | grep redis

# Iniciar Redis
docker run -d -p 6379:6379 redis:7-alpine
```

### Error: "WebSocket connection failed"

Verificar:
1. Dominio público accesible
2. Certificado SSL válido
3. Puerto 8000 abierto
4. URL correcta en Twilio webhook

### Alta latencia (>1000ms)

- Verificar ubicación servidor (preferir EU/US)
- Revisar conectividad a APIs
- Ajustar buffers de audio
- Verificar recursos (CPU/RAM)

### Error: "Invalid API key"

Verificar en `.env`:
- `OPENAI_API_KEY` válida
- `ELEVENLABS_API_KEY` válida
- `CLIENT_API_KEY` correcta

## 📞 Soporte

**MPM Solutions Spain SL**
- Email: marti@mpmsolutionsspain.com
- Teléfono: +34 638 88 81 82

## 📅 Fases de Implementación

Según la propuesta, el proyecto se divide en 6 fases:

- **Fase 0** (1 semana): Descubrimiento clínico ✓
- **Fase 1** (2 semanas): Canal de voz Twilio
- **Fase 2** (1 semana): TTS ElevenLabs
- **Fase 3** (1-2 semanas): NLU + diálogo Realtime
- **Fase 4** (1 semana): Voice Bridge + API
- **Fase 5** (1 semana): Observabilidad + GDPR
- **Fase 6** (1-2 semanas): QA + UAT + Demo

**Duración total estimada:** 9-12 semanas

## 🎯 Próximos Pasos

1. ✅ Descomprimir proyecto
2. ⬜ Configurar variables de entorno
3. ⬜ Instalar dependencias
4. ⬜ Configurar Twilio
5. ⬜ Personalizar diccionarios
6. ⬜ Ejecutar tests
7. ⬜ Desplegar en staging
8. ⬜ Pruebas con personal clínico
9. ⬜ Desplegar en producción

## 📚 Recursos Adicionales

- [Documentación Twilio Media Streams](https://www.twilio.com/docs/voice/media-streams)
- [OpenAI Realtime API](https://platform.openai.com/docs/guides/realtime)
- [ElevenLabs API](https://elevenlabs.io/docs/api-reference)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

---

**Versión:** 1.0.0  
**Fecha:** Octubre 2025  
**Autor:** MPM Solutions Spain SL
