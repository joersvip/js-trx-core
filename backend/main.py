from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.v1.health import router as health_router
from api.v1.exchange import router as exchange_router
from api.v1.analysis import router as analysis_router
from api.v1.risk import router as risk_router
from api.v1.orders import router as orders_router
from core.config import settings
from services.exchange.manager import exchange_manager
import asyncio

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    # Start WS connections in background
    adapter = exchange_manager.get_adapter("binance")
    if adapter:
        await adapter.subscribe_ticker("BTCUSDT")
        await adapter.subscribe_ticker("ETHUSDT")
    asyncio.create_task(exchange_manager.start_all())

@app.on_event("shutdown")
async def shutdown_event():
    await exchange_manager.stop_all()

app.include_router(health_router, prefix=f"{settings.API_V1_STR}/health", tags=["health"])
app.include_router(exchange_router, prefix=f"{settings.API_V1_STR}/exchange", tags=["exchange"])
app.include_router(analysis_router, prefix=f"{settings.API_V1_STR}/analysis", tags=["analysis"])
app.include_router(risk_router, prefix=f"{settings.API_V1_STR}/risk", tags=["risk"])
app.include_router(orders_router, prefix=f"{settings.API_V1_STR}/orders", tags=["orders"])

