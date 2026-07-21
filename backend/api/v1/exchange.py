from fastapi import APIRouter, HTTPException
from database.redis import redis_client
from services.exchange.manager import exchange_manager
import json

router = APIRouter()

@router.get("/status")
async def get_exchange_status():
    status = {}
    for name, adapter in exchange_manager.exchanges.items():
        status[name] = {
            "connected": adapter.is_connected,
            "latency_ms": adapter.latency_ms,
            "reconnect_count": adapter.reconnect_count,
            "packet_loss": adapter.packet_loss,
            "last_heartbeat": adapter.last_heartbeat
        }
    return status

@router.get("/market/{exchange}/{symbol}")
async def get_market_data(exchange: str, symbol: str):
    adapter = exchange_manager.get_adapter(exchange)
    if not adapter:
        raise HTTPException(status_code=404, detail="Exchange not found")
        
    ticker_key = f"{exchange}:ticker:{symbol}"
    depth_key = f"{exchange}:depth:{symbol}"
    
    ticker_data = await redis_client.hgetall(ticker_key)
    depth_data_raw = await redis_client.get(depth_key)
    
    depth_data = json.loads(depth_data_raw) if depth_data_raw else {"bids": [], "asks": []}
    
    if not ticker_data:
        return {"status": "waiting_for_data"}
        
    return {
        "status": "ok",
        "symbol": symbol,
        "price": ticker_data.get("price"),
        "volume": ticker_data.get("volume"),
        "timestamp": ticker_data.get("timestamp"),
        "orderbook": depth_data
    }
