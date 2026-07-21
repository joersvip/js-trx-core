import json
import asyncio
import time
import websockets
import aiohttp
import logging
import hmac
import hashlib
from urllib.parse import urlencode
from services.exchange.base import BaseExchangeAdapter
from database.redis import redis_client
from database.session import AsyncSessionLocal
from models.market import MarketTick
from services.trading.pipeline import trading_pipeline

logger = logging.getLogger(__name__)

class BinanceAdapter(BaseExchangeAdapter):
    def __init__(self, api_key: str = None, api_secret: str = None):
        super().__init__("binance", api_key, api_secret)
        self.ws_url = "wss://stream.binance.com:9443/ws"
        self.rest_url = "https://api.binance.com/api/v3"
        self.ws = None
        self._listen_task = None
        self._ping_task = None
        self.symbols = set()
        
    def _generate_signature(self, query_string: str) -> str:
        if not self.api_secret: return ""
        return hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

    async def create_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None, params: dict = None):
        if not self.api_key or not self.api_secret:
            raise Exception("API Key and Secret not configured for Binance")
        
        endpoint = "/order"
        query = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": quantity,
            "timestamp": int(time.time() * 1000)
        }
        if price and order_type.upper() in ["LIMIT", "STOP_LOSS_LIMIT", "TAKE_PROFIT_LIMIT"]:
            query["price"] = price
            query["timeInForce"] = "GTC"
            
        if params:
            query.update(params)
            
        query_string = urlencode(query)
        signature = self._generate_signature(query_string)
        
        headers = {"X-MBX-APIKEY": self.api_key}
        url = f"{self.rest_url}{endpoint}?{query_string}&signature={signature}"
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers) as resp:
                data = await resp.json()
                if resp.status != 200:
                    raise Exception(f"Binance API Error: {data.get('msg', 'Unknown Error')}")
                return data

    async def cancel_order(self, symbol: str, order_id: str):
         if not self.api_key or not self.api_secret:
             raise Exception("API Key and Secret not configured")
         
         endpoint = "/order"
         query = {
             "symbol": symbol.upper(),
             "orderId": order_id,
             "timestamp": int(time.time() * 1000)
         }
         query_string = urlencode(query)
         signature = self._generate_signature(query_string)
         
         headers = {"X-MBX-APIKEY": self.api_key}
         url = f"{self.rest_url}{endpoint}?{query_string}&signature={signature}"
         
         async with aiohttp.ClientSession() as session:
             async with session.delete(url, headers=headers) as resp:
                 return await resp.json()

    async def cancel_all_orders(self, symbol: str):
         if not self.api_key or not self.api_secret:
             raise Exception("API Key and Secret not configured")
         
         endpoint = "/openOrders"
         query = {
             "symbol": symbol.upper(),
             "timestamp": int(time.time() * 1000)
         }
         query_string = urlencode(query)
         signature = self._generate_signature(query_string)
         
         headers = {"X-MBX-APIKEY": self.api_key}
         url = f"{self.rest_url}{endpoint}?{query_string}&signature={signature}"
         
         async with aiohttp.ClientSession() as session:
             async with session.delete(url, headers=headers) as resp:
                 return await resp.json()

    async def connect_ws(self):
        try:
            start_time = time.time()
            self.ws = await websockets.connect(self.ws_url)
            self.latency_ms = int((time.time() - start_time) * 1000)
            self.is_connected = True
            self.last_heartbeat = time.time()
            self._listen_task = asyncio.create_task(self._listen())
            self._ping_task = asyncio.create_task(self._keepalive())
            
            for symbol in self.symbols:
                await self._send_subscribe(symbol)
                
        except Exception as e:
            self.is_connected = False
            self.reconnect_count += 1
            logger.error(f"Binance WS connection failed: {e}")
            await asyncio.sleep(5)
            await self.connect_ws()

    async def _send_subscribe(self, symbol: str):
        if self.ws and self.is_connected:
            stream = f"{symbol.lower()}@ticker"
            payload = {
                "method": "SUBSCRIBE",
                "params": [stream, f"{symbol.lower()}@depth20@100ms"],
                "id": int(time.time())
            }
            await self.ws.send(json.dumps(payload))

    async def subscribe_ticker(self, symbol: str):
        self.symbols.add(symbol)
        await self._send_subscribe(symbol)

    async def disconnect_ws(self):
        if self.ws:
            await self.ws.close()
        if self._listen_task:
            self._listen_task.cancel()
        if self._ping_task:
            self._ping_task.cancel()
        self.is_connected = False

    async def _keepalive(self):
        while self.is_connected:
            try:
                start_ping = time.time()
                await self.ws.ping()
                self.latency_ms = int((time.time() - start_ping) * 1000)
                self.last_heartbeat = time.time()
                await redis_client.set("binance:health:latency", self.latency_ms)
                await redis_client.set("binance:health:status", "connected")
                await asyncio.sleep(10)
            except Exception:
                self.is_connected = False
                break

    async def _listen(self):
        while self.is_connected:
            try:
                message = await self.ws.recv()
                data = json.loads(message)
                self.last_heartbeat = time.time()
                
                if "e" in data and data["e"] == "24hrTicker":
                    symbol = data["s"]
                    price = float(data["c"])
                    vol = float(data["v"])
                    
                    await redis_client.hset(f"binance:ticker:{symbol}", mapping={
                        "price": price,
                        "volume": vol,
                        "timestamp": int(time.time() * 1000)
                    })
                    asyncio.create_task(self._save_tick(symbol, price, vol))
                    
                    # Occasionally trigger pipeline (throttle in production)
                    if int(time.time()) % 15 == 0:
                        asyncio.create_task(trading_pipeline.process_tick(self.name, symbol))
                    
                elif "lastUpdateId" in data:
                    symbol = "BTCUSDT" # Extract properly in production
                    await redis_client.set(f"binance:depth:{symbol}", json.dumps({
                        "bids": data.get("bids", []),
                        "asks": data.get("asks", [])
                    }))

            except websockets.exceptions.ConnectionClosed:
                self.is_connected = False
                self.reconnect_count += 1
                logger.warning("Binance WS Closed, reconnecting...")
                asyncio.create_task(self.connect_ws())
                break
            except Exception as e:
                self.packet_loss += 1
                logger.error(f"Binance WS Error: {e}")

    async def _save_tick(self, symbol: str, price: float, vol: float):
        try:
            async with AsyncSessionLocal() as session:
                tick = MarketTick(exchange=self.name, symbol=symbol, price=price, volume=vol)
                session.add(tick)
                await session.commit()
        except Exception as e:
            logger.error(f"DB Save Error: {e}")

    async def get_orderbook(self, symbol: str, limit: int = 100):
        async with aiohttp.ClientSession() as session:
            url = f"{self.rest_url}/depth?symbol={symbol.upper()}&limit={limit}"
            async with session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                return None
