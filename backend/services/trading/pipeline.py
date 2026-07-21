from services.analysis.engine import analysis_engine
from services.risk.engine import risk_manager
from services.execution.engine import execution_engine
from database.redis import redis_client
import logging

logger = logging.getLogger(__name__)

class TradingPipeline:
    async def process_tick(self, exchange_name: str, symbol: str):
        # 1. AI Analysis
        decision = await analysis_engine.analyze(exchange_name, symbol)
        if not decision or decision['action'] == 'HOLD':
            return
            
        # Get current price
        ticker = await redis_client.hgetall(f"{exchange_name}:ticker:{symbol}")
        if not ticker or 'price' not in ticker:
            return
            
        current_price = float(ticker['price'])
        
        # 2. Risk Manager Validation
        approved, reason, qty = await risk_manager.validate_trade(
            symbol, decision['action'], current_price, decision['confidence'], decision['risk_score']
        )
        
        if not approved:
            logger.info(f"Trade rejected by Risk Manager: {reason}")
            # Optionally log rejection to DB
            return
            
        # 3. Execution (Market Order Default for AI)
        await execution_engine.execute_order(
            exchange_name=exchange_name,
            symbol=symbol,
            side=decision['action'],
            order_type="MARKET",
            quantity=qty
        )

trading_pipeline = TradingPipeline()
