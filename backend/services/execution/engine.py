import logging
import asyncio
from database.session import AsyncSessionLocal
from models.execution import OrderLog
from services.exchange.manager import exchange_manager

logger = logging.getLogger(__name__)

class ExecutionEngine:
    async def execute_order(self, exchange_name: str, symbol: str, side: str, order_type: str, quantity: float, price: float = None):
        adapter = exchange_manager.get_adapter(exchange_name)
        if not adapter:
            await self._log_order(exchange_name, symbol, side, order_type, quantity, price, "FAILED", error="Exchange adapter not found")
            return False
            
        retry_count = 3
        for attempt in range(retry_count):
            try:
                # Call official exchange API
                resp = await adapter.create_order(symbol, side, order_type, quantity, price)
                
                await self._log_order(exchange_name, symbol, side, order_type, quantity, price, "FILLED", api_order_id=str(resp.get('orderId')))
                return True
                
            except Exception as e:
                logger.error(f"Execution attempt {attempt+1} failed: {e}")
                if attempt == retry_count - 1:
                    await self._log_order(exchange_name, symbol, side, order_type, quantity, price, "FAILED", error=str(e))
                    return False
                await asyncio.sleep(1)

    async def cancel_order(self, exchange_name: str, symbol: str, order_id: str):
         adapter = exchange_manager.get_adapter(exchange_name)
         if adapter:
             return await adapter.cancel_order(symbol, order_id)
         return None

    async def cancel_all_orders(self, exchange_name: str, symbol: str):
         adapter = exchange_manager.get_adapter(exchange_name)
         if adapter:
             return await adapter.cancel_all_orders(symbol)
         return None

    async def _log_order(self, exchange, symbol, side, type, qty, price, status, api_order_id=None, error=None):
        try:
            async with AsyncSessionLocal() as session:
                log = OrderLog(
                    exchange=exchange,
                    symbol=symbol,
                    order_type=type,
                    side=side,
                    quantity=qty,
                    price=price or 0.0,
                    status=status,
                    api_order_id=api_order_id,
                    error_message=error
                )
                session.add(log)
                await session.commit()
        except Exception as e:
            logger.error(f"Failed to log order: {e}")

execution_engine = ExecutionEngine()
