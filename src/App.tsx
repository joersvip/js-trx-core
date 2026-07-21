/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { useEffect, useState } from 'react';
import { Activity, Database, Server, Settings, HardDrive, Network, TrendingUp, AlertTriangle } from 'lucide-react';
import { ProfitCurveChart, PerformanceChart } from './components/DashboardCharts';

interface SystemStatus {
  status: string;
  database: string;
  redis: string;
  version: string;
}

interface ExchangeStatus {
  connected: boolean;
  latency_ms: number;
  reconnect_count: number;
  packet_loss: number;
  last_heartbeat: number;
}

interface MarketData {
  status: string;
  symbol?: string;
  price?: string;
  volume?: string;
  timestamp?: string;
  orderbook?: {
    bids: string[][];
    asks: string[][];
  };
}

interface AIAnalysis {
  action: string;
  confidence: number;
  risk_score: number;
  reason: string;
  indicators: Record<string, number>;
  timestamp: string;
}

interface RiskSettings {
  risk_percentage: number;
  max_daily_loss: number;
  max_drawdown: number;
  max_position: number;
  auto_stop_trading: boolean;
  daily_profit_target: number;
}

interface OrderLog {
  id: number;
  exchange: string;
  symbol: string;
  order_type: string;
  side: string;
  price: number;
  quantity: number;
  status: string;
  api_order_id: string | null;
  error_message: string | null;
  timestamp: string;
}

export default function App() {
  const [systemStatus, setSystemStatus] = useState<SystemStatus | null>(null);
  const [exchangeStatus, setExchangeStatus] = useState<Record<string, ExchangeStatus> | null>(null);
  const [marketData, setMarketData] = useState<MarketData | null>(null);
  const [aiAnalysis, setAiAnalysis] = useState<AIAnalysis | null>(null);
  const [riskSettings, setRiskSettings] = useState<RiskSettings | null>(null);
  const [orders, setOrders] = useState<OrderLog[]>([]);
  const [activeView, setActiveView] = useState('overview'); // State to control view
  
  const [loading, setLoading] = useState(true);
  const [apiError, setApiError] = useState<string | null>(null);

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const [healthRes, exchangeRes, marketRes, analysisRes, riskRes, ordersRes] = await Promise.all([
          fetch('/api/v1/health').catch(() => null),
          fetch('/api/v1/exchange/status').catch(() => null),
          fetch('/api/v1/exchange/market/binance/BTCUSDT').catch(() => null),
          fetch('/api/v1/analysis/current/binance/BTCUSDT').catch(() => null),
          fetch('/api/v1/risk/settings').catch(() => null),
          fetch('/api/v1/orders/').catch(() => null)
        ]);

        if (healthRes && healthRes.ok) {
          setSystemStatus(await healthRes.json());
          setApiError(null);
        } else {
          setSystemStatus({ status: 'error', database: 'error', redis: 'error', version: 'unknown' });
          setApiError("Backend API unavailable. Ensure docker-compose is running.");
        }

        if (exchangeRes && exchangeRes.ok) {
          setExchangeStatus(await exchangeRes.json());
        }

        if (marketRes && marketRes.ok) {
          setMarketData(await marketRes.json());
        }

        if (analysisRes && analysisRes.ok) {
           setAiAnalysis(await analysisRes.json());
        }
        
        if (riskRes && riskRes.ok) {
           setRiskSettings(await riskRes.json());
        }
        
        if (ordersRes && ordersRes.ok) {
           setOrders(await ordersRes.json());
        }
      } catch (e: any) {
        setSystemStatus({ status: 'offline', database: 'offline', redis: 'offline', version: 'offline' });
        setApiError(e.message || "Connection refused to backend API");
      } finally {
        setLoading(false);
      }
    };

    fetchStatus();
    const interval = setInterval(fetchStatus, 2000);
    return () => clearInterval(interval);
  }, []);

  const binanceStatus = exchangeStatus?.binance;
  const isBinanceConnected = binanceStatus?.connected;
  
  const formatPrice = (price?: string) => {
    if (!price) return '0.00';
    return parseFloat(price).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  };

  return (
    <div className="w-full h-screen bg-zinc-950 text-zinc-100 font-sans overflow-hidden flex flex-col p-6 border border-zinc-800">
      <div className="flex justify-between items-end mb-6 border-b border-zinc-800 pb-4">
        <div className="flex flex-col">
          <span className="text-xs font-mono text-emerald-500 tracking-widest uppercase mb-1">System Kernel v4.2.0-kali</span>
          <h1 className="text-3xl font-bold tracking-tight text-white">
            TRX-CORE <span className="font-light text-zinc-500">AI AUTO-TRADER</span>
          </h1>
        </div>
        <div className="flex items-center gap-6">
          <div className="flex flex-col items-end">
            <span className="text-[10px] uppercase text-zinc-500 font-bold">System Epoch</span>
            <span className="font-mono text-sm">{loading ? 'Initializing Node...' : 'Node Active'}</span>
          </div>
          <div className="px-3 py-1 bg-emerald-500/10 border border-emerald-500/50 rounded-full flex items-center gap-2">
            <div className={`w-2 h-2 rounded-full ${loading ? 'bg-yellow-500' : (systemStatus?.status === 'ok' ? 'bg-emerald-500' : 'bg-red-500')}`}></div>
            <span className={`text-xs font-bold uppercase ${systemStatus?.status === 'ok' ? 'text-emerald-500' : 'text-red-500'}`}>
              Master Node: {loading ? 'BOOTING' : (systemStatus?.status === 'ok' ? 'ACTIVE' : 'ERROR')}
            </span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-12 grid-rows-6 gap-4 flex-1">
        
        {/* Realtime Market Price (Large Display) */}
        <div className="col-span-8 row-span-2 bg-zinc-900/50 border border-zinc-800 rounded-xl p-5 flex flex-col justify-between">
          <div className="flex justify-between items-start">
            <h3 className="text-sm font-bold uppercase text-zinc-400 flex items-center gap-2">
              <div className="w-1 h-4 bg-blue-500"></div>
              Market TICKER: BTC/USDT
            </h3>
            <span className={`text-xs font-mono font-bold ${isBinanceConnected ? 'text-emerald-500' : 'text-red-500'}`}>
              {isBinanceConnected ? 'LIVE FEED' : 'DISCONNECTED'}
            </span>
          </div>
          
          <div className="flex items-end justify-between">
            <div className="flex flex-col">
              <span className="text-[10px] uppercase text-zinc-500 font-bold mb-1">Real-time Spot Price</span>
              <span className="text-6xl font-light text-white tracking-tight">
                {apiError ? 'ERROR' : (marketData?.price ? `$${formatPrice(marketData.price)}` : 'WAITING...')}
              </span>
            </div>
            
            <div className="flex gap-8">
              <div className="flex flex-col text-right">
                <span className="text-[10px] uppercase text-zinc-500 font-bold">24h Volume (BTC)</span>
                <span className="text-2xl font-mono text-zinc-300">
                  {marketData?.volume ? parseFloat(marketData.volume).toLocaleString(undefined, {maximumFractionDigits: 2}) : '0.00'}
                </span>
              </div>
              <div className="flex flex-col text-right">
                <span className="text-[10px] uppercase text-zinc-500 font-bold">Data Source</span>
                <span className="text-2xl font-mono text-blue-400">BINANCE</span>
              </div>
            </div>
          </div>
        </div>

        {/* Exchange Connection Health */}
        <div className="col-span-4 row-span-2 bg-zinc-900/50 border border-zinc-800 rounded-xl p-5">
          <h3 className="text-xs font-bold uppercase text-zinc-500 mb-4 flex items-center gap-2">
            <TrendingUp className="w-4 h-4" />
            Exchange Connector
          </h3>
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-mono">Binance WebSocket</span>
            <span className={`text-xs font-bold ${isBinanceConnected ? 'text-emerald-500' : 'text-red-500'}`}>
              {apiError ? 'FAILED' : (isBinanceConnected ? 'CONNECTED' : 'CONNECTING...')}
            </span>
          </div>
          
          <div className="grid grid-cols-2 gap-4 mt-6">
             <div className="flex flex-col">
              <span className="text-lg font-mono text-white">{binanceStatus?.latency_ms || 0}<span className="text-xs text-zinc-500">ms</span></span>
              <span className="text-[9px] uppercase text-zinc-600">WS Latency</span>
            </div>
            <div className="flex flex-col">
              <span className="text-lg font-mono text-white">{binanceStatus?.reconnect_count || 0}</span>
              <span className="text-[9px] uppercase text-zinc-600">Reconnects</span>
            </div>
            <div className="flex flex-col">
              <span className="text-lg font-mono text-white">{binanceStatus?.packet_loss || 0}</span>
              <span className="text-[9px] uppercase text-zinc-600">Packet Loss</span>
            </div>
            <div className="flex flex-col">
              <span className="text-lg font-mono text-white">PostgreSQL</span>
              <span className="text-[9px] uppercase text-zinc-600">Archiving</span>
            </div>
          </div>
        </div>

        {/* Order Book Depth */}
        <div className="col-span-4 row-span-3 bg-zinc-900/50 border border-zinc-800 rounded-xl p-5 flex flex-col">
          <h3 className="text-xs font-bold uppercase text-zinc-500 mb-4">Market Depth (Order Book)</h3>
          {apiError ? (
            <div className="flex-1 flex items-center justify-center text-red-500 text-sm font-mono text-center px-4">
              {apiError}
            </div>
          ) : (
            <div className="flex-1 flex flex-col font-mono text-[10px] overflow-hidden">
              <div className="flex justify-between text-zinc-600 mb-2 border-b border-zinc-800 pb-1">
                <span>Price (USDT)</span>
                <span>Amount (BTC)</span>
              </div>
              
              {/* Asks (Sell Orders) - Red */}
              <div className="flex flex-col-reverse flex-1 overflow-hidden space-y-reverse space-y-1 mb-2">
                {marketData?.orderbook?.asks?.slice(0, 8).map((ask, i) => (
                  <div key={`ask-${i}`} className="flex justify-between text-red-400 relative">
                    <div className="absolute right-0 top-0 h-full bg-red-500/10" style={{ width: `${Math.min(100, parseFloat(ask[1]) * 10)}%` }}></div>
                    <span className="z-10">{parseFloat(ask[0]).toFixed(2)}</span>
                    <span className="z-10">{parseFloat(ask[1]).toFixed(4)}</span>
                  </div>
                ))}
              </div>
              
              {/* Spread / Current Price */}
              <div className="flex justify-between items-center py-2 border-y border-zinc-800 bg-zinc-900/80 mb-2">
                <span className="text-sm font-bold text-white">{marketData?.price ? formatPrice(marketData.price) : '---'}</span>
                <span className="text-zinc-500">SPREAD</span>
              </div>
              
              {/* Bids (Buy Orders) - Green */}
              <div className="flex flex-col flex-1 overflow-hidden space-y-1">
                 {marketData?.orderbook?.bids?.slice(0, 8).map((bid, i) => (
                  <div key={`bid-${i}`} className="flex justify-between text-emerald-400 relative">
                    <div className="absolute right-0 top-0 h-full bg-emerald-500/10" style={{ width: `${Math.min(100, parseFloat(bid[1]) * 10)}%` }}></div>
                    <span className="z-10">{parseFloat(bid[0]).toFixed(2)}</span>
                    <span className="z-10">{parseFloat(bid[1]).toFixed(4)}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* AI Analysis Engine */}
        <div className="col-span-8 row-span-3 bg-zinc-900/50 border border-zinc-800 rounded-xl p-5 flex flex-col justify-between">
          <div className="flex justify-between">
            <h3 className="text-sm font-bold uppercase text-zinc-400 flex items-center gap-2">
              <div className="w-1 h-4 bg-emerald-500"></div>
              AI Analysis Engine
            </h3>
            <span className="text-xs font-mono text-zinc-500 underline">Scoring v2.0</span>
          </div>
          
          <div className="grid grid-cols-3 gap-4 mt-4">
            <div className="flex flex-col bg-zinc-950 p-4 rounded-lg border border-zinc-800">
              <span className="text-[10px] uppercase text-zinc-500 font-bold mb-2">Recommendation</span>
              <span className={`text-4xl font-light tracking-tight ${aiAnalysis?.action === 'BUY' ? 'text-emerald-400' : (aiAnalysis?.action === 'SELL' ? 'text-red-400' : 'text-zinc-400')}`}>
                 {aiAnalysis?.action || 'WAIT'}
              </span>
            </div>
            
            <div className="flex flex-col bg-zinc-950 p-4 rounded-lg border border-zinc-800">
              <span className="text-[10px] uppercase text-zinc-500 font-bold mb-2">Confidence Score</span>
              <span className="text-4xl font-light text-white tracking-tight">
                {aiAnalysis?.confidence ? `${aiAnalysis.confidence}%` : '--'}
              </span>
            </div>

            <div className="flex flex-col bg-zinc-950 p-4 rounded-lg border border-zinc-800">
              <span className="text-[10px] uppercase text-zinc-500 font-bold mb-2">Risk Level</span>
              <span className="text-4xl font-light text-amber-400 tracking-tight">
                {aiAnalysis?.risk_score ? `${aiAnalysis.risk_score.toFixed(1)}` : '--'}
              </span>
            </div>
          </div>

          <div className="mt-4 flex flex-col gap-2">
            <span className="text-[10px] uppercase text-zinc-500 font-bold">AI Reasoning</span>
            <div className="bg-zinc-950 p-4 rounded-lg border border-zinc-800 font-mono text-xs text-zinc-300">
               {aiAnalysis?.reason || 'Awaiting real-time market data...'}
            </div>
          </div>

          <div className="mt-4 flex gap-6 text-[10px] font-mono text-zinc-500 uppercase">
             <span>RSI: <span className="text-white">{aiAnalysis?.indicators?.rsi ?? '--'}</span></span>
             <span>MACD: <span className="text-white">{aiAnalysis?.indicators?.macd ?? '--'}</span></span>
             <span>VWAP: <span className="text-white">{aiAnalysis?.indicators?.vwap ?? '--'}</span></span>
             <span>CCI: <span className="text-white">{aiAnalysis?.indicators?.cci ?? '--'}</span></span>
          </div>
        </div>

        {/* Risk Settings Manager */}
        <div className="col-span-6 row-span-3 bg-zinc-900/50 border border-zinc-800 rounded-xl p-5 flex flex-col">
          <div className="flex justify-between mb-4">
            <h3 className="text-sm font-bold uppercase text-zinc-400 flex items-center gap-2">
              <div className="w-1 h-4 bg-amber-500"></div>
              Risk Engine Parameters
            </h3>
            <span className="text-xs font-mono text-zinc-500 bg-zinc-950 px-2 py-1 rounded border border-zinc-800">LOCKED</span>
          </div>
          
          <div className="grid grid-cols-2 gap-x-6 gap-y-4 flex-1">
            <div className="flex justify-between items-center bg-zinc-950 p-3 rounded border border-zinc-800">
              <span className="text-[10px] uppercase text-zinc-500 font-bold">Position Size Risk</span>
              <span className="font-mono text-sm text-white">{riskSettings?.risk_percentage ?? '1.0'}%</span>
            </div>
            <div className="flex justify-between items-center bg-zinc-950 p-3 rounded border border-zinc-800">
              <span className="text-[10px] uppercase text-zinc-500 font-bold">Max Daily Loss</span>
              <span className="font-mono text-sm text-white">{riskSettings?.max_daily_loss ?? '5.0'}%</span>
            </div>
            <div className="flex justify-between items-center bg-zinc-950 p-3 rounded border border-zinc-800">
              <span className="text-[10px] uppercase text-zinc-500 font-bold">Max Drawdown</span>
              <span className="font-mono text-sm text-white">{riskSettings?.max_drawdown ?? '10.0'}%</span>
            </div>
            <div className="flex justify-between items-center bg-zinc-950 p-3 rounded border border-zinc-800">
              <span className="text-[10px] uppercase text-zinc-500 font-bold">Max Position Value</span>
              <span className="font-mono text-sm text-white">${riskSettings?.max_position ?? '1000'}</span>
            </div>
            <div className="flex justify-between items-center bg-zinc-950 p-3 rounded border border-zinc-800">
              <span className="text-[10px] uppercase text-zinc-500 font-bold">Daily Profit Target</span>
              <span className="font-mono text-sm text-white">{riskSettings?.daily_profit_target ?? '5.0'}%</span>
            </div>
             <div className="flex justify-between items-center bg-zinc-950 p-3 rounded border border-zinc-800">
              <span className="text-[10px] uppercase text-zinc-500 font-bold">Auto Stop Trading</span>
              <div className={`w-3 h-3 rounded-full ${riskSettings?.auto_stop_trading ? 'bg-emerald-500' : 'bg-zinc-700'}`}></div>
            </div>
          </div>
        </div>

        {/* Execution Log / Order History */}
        <div className="col-span-6 row-span-3 bg-zinc-900/50 border border-zinc-800 rounded-xl p-5 flex flex-col">
          <div className="flex justify-between mb-4">
             <h3 className="text-sm font-bold uppercase text-zinc-400 flex items-center gap-2">
                <div className="w-1 h-4 bg-purple-500"></div>
                Execution Engine Logs
              </h3>
              <span className="text-xs font-mono text-zinc-500">REST API</span>
          </div>
          <div className="flex-1 overflow-y-auto font-mono text-[10px] space-y-2 pr-2">
            {orders.length === 0 ? (
               <div className="text-zinc-600 text-center mt-10">No orders executed yet.</div>
            ) : (
               orders.map((order) => (
                 <div key={order.id} className="bg-zinc-950 p-3 rounded border border-zinc-800 flex flex-col gap-1">
                   <div className="flex justify-between items-center">
                     <div className="flex gap-2 items-center">
                       <span className={`font-bold ${order.side === 'BUY' ? 'text-emerald-400' : 'text-red-400'}`}>{order.side}</span>
                       <span className="text-white">{order.symbol}</span>
                       <span className="text-zinc-500">{order.order_type}</span>
                     </div>
                     <span className={`px-2 py-0.5 rounded text-[8px] font-bold ${
                        order.status === 'FILLED' ? 'bg-emerald-500/20 text-emerald-500' : 
                        order.status === 'FAILED' ? 'bg-red-500/20 text-red-500' : 
                        'bg-zinc-800 text-zinc-400'
                     }`}>
                       {order.status}
                     </span>
                   </div>
                   <div className="flex justify-between text-zinc-500">
                     <span>Qty: {order.quantity} | Px: {order.price || 'MKT'}</span>
                     <span>{new Date(order.timestamp).toLocaleTimeString()}</span>
                   </div>
                   {order.error_message && (
                     <div className="text-red-400 text-[9px] mt-1 break-words">
                       ERR: {order.error_message}
                     </div>
                   )}
                 </div>
               ))
            )}
          </div>
        </div>

        {/* System & Database Health */}
        <div className="col-span-8 row-span-1 bg-zinc-900/50 border border-zinc-800 rounded-xl px-5 flex items-center justify-between">
          <div className="flex gap-4 font-mono text-[11px]">
             {apiError && (
                 <span className="text-red-500 flex items-center gap-1 font-bold">
                    <AlertTriangle className="w-4 h-4" />
                    CONNECTION FAILED: {apiError}
                 </span>
             )}
             {!apiError && (
                 <>
                   <span className="text-zinc-500">[WS_CLIENT] Streaming trades via aiohttp/websockets</span>
                   <span className="text-zinc-500">[DB_SYNC] Background tasks committing to PG asyncpg</span>
                 </>
             )}
          </div>
          <div className="flex gap-1">
            <div className="w-3 h-3 bg-zinc-950 rounded-sm"></div>
            <div className="w-3 h-3 bg-zinc-950 rounded-sm"></div>
            <div className="w-3 h-3 bg-zinc-950/20 rounded-sm"></div>
            <div className="w-3 h-3 bg-zinc-950/20 rounded-sm"></div>
          </div>
        </div>
      </div>

      <div className="mt-6 flex justify-between items-center text-[10px] text-zinc-600 font-mono tracking-widest">
        <div className="flex gap-4">
          <span>LOC: /app/services/exchange/manager.py</span>
          <span>MODE: PRODUCTION_STRICT</span>
          <span>ADAPTER: BINANCE_WS</span>
        </div>
        <div>
          <span>KALI LINUX ENTERPRISE ARCHITECTURE &copy; 2026</span>
        </div>
      </div>
    </div>
  );
}

