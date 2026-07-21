from fastapi import APIRouter, Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST, Counter, Gauge

router = APIRouter()

# Contoh metrik
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP Requests')
CPU_USAGE = Gauge('cpu_usage_percent', 'CPU Usage Percent')

@router.get("/metrics")
async def get_metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
