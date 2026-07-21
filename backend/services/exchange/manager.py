from services.exchange.binance import BinanceAdapter
import asyncio

class ExchangeManager:
    def __init__(self):
        self.exchanges = {}
        
    def register_exchange(self, adapter):
        self.exchanges[adapter.name] = adapter
        
    async def start_all(self):
        for name, adapter in self.exchanges.items():
            await adapter.connect_ws()
            
    async def stop_all(self):
        for name, adapter in self.exchanges.items():
            await adapter.disconnect_ws()

    def get_adapter(self, name: str):
        return self.exchanges.get(name)

exchange_manager = ExchangeManager()

# Pre-register Binance
binance = BinanceAdapter()
exchange_manager.register_exchange(binance)
