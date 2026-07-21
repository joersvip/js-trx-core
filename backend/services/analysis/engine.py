import logging
import aiohttp
from database.session import AsyncSessionLocal
from models.analysis import AIDecision
from services.exchange.manager import exchange_manager
from utils.indicators import calc_ema, calc_macd_full, calc_rsi, calc_vwap, calc_atr, calc_cci, calc_stoch

logger = logging.getLogger(__name__)

class AIAnalysisEngine:
    async def analyze(self, exchange_name: str, symbol: str):
        adapter = exchange_manager.get_adapter(exchange_name)
        if not adapter:
            return None
            
        async with aiohttp.ClientSession() as session:
            url = f"{adapter.rest_url}/klines?symbol={symbol}&interval=15m&limit=100"
            try:
                async with session.get(url) as resp:
                    if resp.status != 200:
                        return None
                    klines = await resp.json()
            except Exception as e:
                logger.error(f"Failed to fetch klines for analysis: {e}")
                return None
                
        if not klines or len(klines) < 50:
            return None

        prices = [float(k[4]) for k in klines]
        latest_price = prices[-1]

        # Calculate indicators
        ema_20 = calc_ema(prices, 20)
        ema_50 = calc_ema(prices, 50)
        macd, macd_signal = calc_macd_full(prices)
        rsi = calc_rsi(prices, 14)
        vwap = calc_vwap(klines)
        atr = calc_atr(klines, 14)
        cci = calc_cci(klines, 20)
        stoch = calc_stoch(klines, 14)

        score = 0
        reasons = []

        # RSI Logic
        if rsi < 30:
            score += 2
            reasons.append(f"RSI is Oversold ({rsi:.2f}).")
        elif rsi > 70:
            score -= 2
            reasons.append(f"RSI is Overbought ({rsi:.2f}).")

        # MACD Logic
        if macd > macd_signal:
            score += 1
            reasons.append("MACD crossed above Signal (Bullish momentum).")
        else:
            score -= 1
            reasons.append("MACD below Signal (Bearish momentum).")

        # EMA Logic
        if ema_20 > ema_50:
            score += 1
            reasons.append("Short EMA(20) > Long EMA(50) indicating uptrend.")
        else:
            score -= 1
            reasons.append("Short EMA(20) < Long EMA(50) indicating downtrend.")

        # VWAP Logic
        if latest_price > vwap:
            score += 1
            reasons.append("Price holding above VWAP (Intraday strength).")
        else:
            score -= 1
            reasons.append("Price below VWAP (Intraday weakness).")
            
        # CCI Logic
        if cci > 100:
            score += 1
            reasons.append("CCI > 100 indicating strong emerging trend.")
        elif cci < -100:
            score -= 1
            reasons.append("CCI < -100 indicating strong downside pressure.")

        if score >= 3:
            action = "BUY"
            confidence = min(50 + (score * 10), 99)
        elif score <= -3:
            action = "SELL"
            confidence = min(50 + (abs(score) * 10), 99)
        else:
            action = "HOLD"
            confidence = 50 + abs(score * 5)
            reasons.append("Market structure shows consolidation. No clear confluence.")

        # High ATR relative to price implies high risk/volatility
        volatility_ratio = (atr / latest_price) * 100 if latest_price else 0
        risk_score = min(100, max(0, volatility_ratio * 10))

        reason_str = " ".join(reasons)

        indicators_json = {
            "rsi": round(rsi, 2),
            "macd": round(macd, 2),
            "macd_signal": round(macd_signal, 2),
            "ema_20": round(ema_20, 2),
            "ema_50": round(ema_50, 2),
            "vwap": round(vwap, 2),
            "atr": round(atr, 2),
            "cci": round(cci, 2),
            "stoch": round(stoch, 2)
        }

        async with AsyncSessionLocal() as db_session:
            decision = AIDecision(
                exchange=exchange_name,
                symbol=symbol,
                action=action,
                confidence=confidence,
                risk_score=risk_score,
                reason=reason_str,
                indicators=indicators_json
            )
            db_session.add(decision)
            await db_session.commit()
            await db_session.refresh(decision)
            
            return {
                "id": decision.id,
                "action": decision.action,
                "confidence": decision.confidence,
                "risk_score": decision.risk_score,
                "reason": decision.reason,
                "indicators": decision.indicators,
                "timestamp": decision.timestamp.isoformat() if decision.timestamp else None
            }

analysis_engine = AIAnalysisEngine()
