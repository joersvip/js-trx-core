from abc import ABC, abstractmethod

class BaseExchangeAdapter(ABC):
    def __init__(self, name: str, api_key: str = None, api_secret: str = None):
        self.name = name
        self.api_key = api_key
        self.api_secret = api_secret
        self.is_connected = False
        self.latency_ms = 0
        self.reconnect_count = 0
        self.packet_loss = 0
        self.last_heartbeat = None

    @abstractmethod
    async def connect_ws(self):
        pass

    @abstractmethod
    async def disconnect_ws(self):
        pass

    @abstractmethod
    async def subscribe_ticker(self, symbol: str):
        pass

    @abstractmethod
    async def get_orderbook(self, symbol: str, limit: int = 100):
        pass
