# Voice Bridge Service

Sistema de agente de voz para captura de traslados hospitalarios.

## Características

- 🎙️ Telefonía en tiempo real con Twilio Media Streams
- 🤖 NLU avanzado con OpenAI Realtime API
- 🗣️ TTS de baja latencia con ElevenLabs Flash v2.5
- 📊 Observabilidad completa (Prometheus + logs estructurados)
- 🔒 GDPR by design
- ⚡ Latencia objetivo: <700ms por turno
- 🎯 SER ≥95% en slots críticos

## Requisitos

- Python 3.11+
- Redis
- Docker & Docker Compose (opcional)

## Instalación

### Desarrollo Local

```bash
# Clonar repositorio
git clone https://github.com/your-org/voice-bridge.git
cd voice-bridge

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# o
venv\Scripts\activate  # Windows

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tus credenciales

# Iniciar Redis
docker run -d -p 6379:6379 redis:7-alpine

# Ejecutar servidor
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Docker

```bash
# Construir y ejecutar
docker-compose up --build

# En producción
docker-compose -f docker-compose.prod.yml up -d
```

## Uso

### Configurar Twilio

1. Comprar número de teléfono en Twilio
2. Configurar webhook de voz:
   - Voice webhook: `https://your-domain.com/voice/webhook`
   - Method: POST

### Hacer una llamada de prueba

Llamar al número de Twilio configurado y seguir las instrucciones del agente.

### Endpoints

- `GET /health` - Health check
- `GET /metrics` - Métricas Prometheus
- `POST /voice/webhook` - Webhook de Twilio
- `WS /voice/stream` - WebSocket para Media Streams

## Testing

```bash
# Ejecutar tests
pytest

# Con coverage
pytest --cov=app --cov-report=html

# Tests específicos
pytest tests/test_validation.py -v
```

## Estructura

```
voice-bridge/
├── app/
│   ├── core/          # Configuración, logging, métricas
│   ├── services/      # Lógica de negocio
│   ├── models/        # Modelos Pydantic
│   ├── utils/         # Utilidades
│   └── dictionaries/  # Diccionarios léxicos
├── tests/             # Tests
└── docker-compose.yml
```

## Métricas

El servicio expone métricas Prometheus en `/metrics`:

- `voice_calls_started_total` - Llamadas iniciadas
- `voice_turn_latency_milliseconds` - Latencia por turno
- `transfers_completed_total` - Traslados completados
- `client_api_errors_total` - Errores de API

## Arquitectura

### Flujo de una llamada

1. Usuario llama al número de Twilio
2. Twilio envía webhook a `/voice/webhook`
3. Se establece conexión WebSocket en `/voice/stream`
4. Audio bidireccional fluye:
   - Usuario → Twilio → Voice Bridge → OpenAI Realtime → Respuesta
   - Respuesta → ElevenLabs TTS → Voice Bridge → Twilio → Usuario
5. Se capturan slots progresivamente
6. Al completar todos los slots, se envía POST a API del cliente
7. Se confirma al usuario con task_id

### Componentes principales

- **TwilioMediaStreamHandler**: Maneja WebSocket y audio bidireccional
- **RealtimeClient**: Integración con OpenAI Realtime API (STT+NLU)
- **ElevenLabsClient**: Text-to-Speech con streaming
- **ConversationStateManager**: Gestión de estado en Redis
- **LexiconAdapter**: Normalización léxica con diccionarios YAML

## Configuración

### Variables de entorno

Ver `.env.example` para todas las variables disponibles.

### Diccionarios

Los diccionarios en `app/dictionaries/` pueden personalizarse por hospital:

- `locations.yaml`: Ubicaciones y aliases
- `acronyms.yaml`: Acrónimos médicos
- `surnames.yaml`: Apellidos comunes (para STT hints)

## Observabilidad

### Logs estructurados

Todos los logs están en formato JSON con:
- `timestamp`: ISO 8601
- `level`: INFO, WARNING, ERROR
- `trace_id`: ID único por conversación
- `call_sid`: ID de llamada Twilio
- `message`: Mensaje del log

### Métricas Prometheus

Disponibles en `/metrics`:

```
# Llamadas
voice_calls_started_total
voice_calls_ended_total

# Latencia
voice_turn_latency_milliseconds

# Errores
voice_errors_total
voice_stream_errors_total

# Barge-ins
voice_barge_ins_total

# Traslados
transfers_completed_total
transfer_errors_total

# API Cliente
client_api_success_total
client_api_errors_total
client_api_timeouts_total
```

## GDPR y Seguridad

- ✅ No se almacena audio por defecto
- ✅ Pseudonimización de MRN en TTS
- ✅ Datos sensibles filtrados en logs
- ✅ Cifrado en tránsito (TLS)
- ✅ Retención configurable en Redis (TTL 1h)

## Troubleshooting

### Error: "WebSocket connection failed"

Verificar que Twilio puede alcanzar tu servidor:
- Dominio público accesible
- Puerto 8000 abierto
- Certificado SSL válido (requerido por Twilio)

### Error: "OpenAI Realtime API timeout"

- Verificar API key
- Revisar límites de rate
- Comprobar conectividad

### Alta latencia (>1000ms)

- Verificar ubicación del servidor (preferir EU/US)
- Revisar latencia de red a OpenAI/ElevenLabs
- Ajustar buffers de audio
- Verificar recursos del servidor (CPU/RAM)

## Desarrollo

### Añadir nuevos slots

1. Actualizar `app/models/enums.py` con nuevo SlotName
2. Modificar `app/models/slots.py` (TransferSlots)
3. Actualizar prompt del sistema en `realtime_client.py`
4. Añadir validación en `app/utils/validation.py`

### Personalizar diccionarios

Editar archivos YAML en `app/dictionaries/`:

```yaml
# locations.yaml
aliases:
  "mi_ubicacion": "Ubicación Canónica Completa"
```

### Ejecutar tests

```bash
# Todos los tests
pytest

# Solo unit tests
pytest -m unit

# Solo integration tests
pytest -m integration

# Con verbosidad
pytest -v -s
```

## Licencia

Proprietary - MPM Solutions Spain SL

## Contacto

- Email: marti@mpmsolutionsspain.com
- Teléfono: +34 638 88 81 82
