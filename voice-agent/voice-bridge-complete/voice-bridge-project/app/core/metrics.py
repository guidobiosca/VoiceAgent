from prometheus_client import Counter, Histogram, Gauge

class Metrics:
    """Prometheus metrics for the voice bridge service"""
    
    # Llamadas
    calls_started = Counter('voice_calls_started_total', 'Total calls started')
    calls_ended = Counter('voice_calls_ended_total', 'Total calls ended')
    
    # Latencia
    turn_latency = Histogram(
        'voice_turn_latency_milliseconds',
        'Latency per conversation turn',
        buckets=[100, 200, 300, 500, 700, 1000, 2000]
    )
    
    # Errores
    errors = Counter('voice_errors_total', 'Total errors')
    stream_errors = Counter('voice_stream_errors_total', 'Stream errors')
    
    # Barge-ins
    barge_ins = Counter('voice_barge_ins_total', 'Barge-in events')
    
    # Traslados
    transfers_completed = Counter('transfers_completed_total', 'Completed transfers')
    transfer_errors = Counter('transfer_errors_total', 'Transfer submission errors')
    
    # API del cliente
    api_success = Counter('client_api_success_total', 'Successful API calls')
    api_errors = Counter('client_api_errors_total', 'API errors', ['status'])
    api_timeouts = Counter('client_api_timeouts_total', 'API timeouts')
    
    # Slots
    slot_fill_rate = Gauge('slot_fill_rate', 'Slot fill rate', ['slot_name'])

metrics = Metrics()
