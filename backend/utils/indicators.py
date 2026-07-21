def calc_sma(prices, window):
    if len(prices) < window: return 0
    return sum(prices[-window:]) / window

def calc_ema(prices, window):
    if not prices: return 0
    k = 2 / (window + 1)
    ema = prices[0]
    for p in prices[1:]:
        ema = p * k + ema * (1 - k)
    return ema

def calc_macd_full(prices):
    if len(prices) < 26: return 0, 0
    macds = []
    for i in range(26, len(prices)+1):
        sub = prices[:i]
        macds.append(calc_ema(sub, 12) - calc_ema(sub, 26))
    signal = calc_ema(macds, 9)
    return macds[-1], signal

def calc_rsi(prices, window=14):
    if len(prices) < window + 1: return 50
    gains = []
    losses = []
    for i in range(1, len(prices)):
        diff = prices[i] - prices[i-1]
        if diff >= 0: gains.append(diff)
        else: losses.append(abs(diff))
    
    avg_gain = sum(gains[-window:]) / window if gains else 0
    avg_loss = sum(losses[-window:]) / window if losses else 0
    
    if avg_loss == 0: return 100
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def calc_vwap(klines):
    cum_vol = 0
    cum_pv = 0
    for k in klines:
        h = float(k[2])
        l = float(k[3])
        c = float(k[4])
        v = float(k[5])
        typ_price = (h + l + c) / 3
        cum_pv += typ_price * v
        cum_vol += v
    return cum_pv / cum_vol if cum_vol else 0

def calc_atr(klines, window=14):
    if len(klines) < window + 1: return 0
    trs = []
    for i in range(1, len(klines)):
        h = float(klines[i][2])
        l = float(klines[i][3])
        pc = float(klines[i-1][4])
        tr = max(h - l, abs(h - pc), abs(l - pc))
        trs.append(tr)
    return sum(trs[-window:]) / window

def calc_cci(klines, window=20):
    if len(klines) < window: return 0
    recent = klines[-window:]
    tps = [(float(k[2])+float(k[3])+float(k[4]))/3 for k in recent]
    sma_tp = sum(tps)/window
    mean_dev = sum([abs(tp - sma_tp) for tp in tps])/window
    if mean_dev == 0: return 0
    return (tps[-1] - sma_tp) / (0.015 * mean_dev)

def calc_stoch(klines, window=14):
    if len(klines) < window: return 50
    recent = klines[-window:]
    highs = [float(k[2]) for k in recent]
    lows = [float(k[3]) for k in recent]
    c = float(recent[-1][4])
    hh = max(highs)
    ll = min(lows)
    if hh == ll: return 50
    return 100 * (c - ll) / (hh - ll)
