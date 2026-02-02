import ccxt
import pandas as pd
from ta.momentum import RSIIndicator
from ta.trend import MACD, EMAIndicator
import time
import winsound

# Connect to Binance
exchange = ccxt.binance({
    'enableRateLimit': True
})

# Strong watchlist (low risk compared to random altcoins)
symbols = [
    'BTC/USDT', 'ETH/USDT', 'SOL/USDT', 'BNB/USDT',
    'XRP/USDT', 'ADA/USDT', 'LINK/USDT', 'MATIC/USDT'
]

timeframe = '1d'   # ✅ 24 საათიანი გრაფიკი
limit = 120        # მეტი ისტორია = უკეთესი ინდიკატორები

##########################################

def fetch_data(symbol):
    ohlcv = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)

    df = pd.DataFrame(
        ohlcv,
        columns=['timestamp','open','high','low','close','volume']
    )

    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    return df

##########################################

def analyze_signals(df):

    # ===== RSI =====
    rsi_indicator = RSIIndicator(close=df['close'], window=14)
    df['RSI'] = rsi_indicator.rsi()

    rsi_now = df['RSI'].iloc[-1]
    rsi_prev = df['RSI'].iloc[-2]
    rsi_change = rsi_now - rsi_prev

    rsi_buy = rsi_now < 30
    rsi_sell = rsi_now > 70

    rsi_speed = ""
    if rsi_change > 8:
        rsi_speed = "📈 RSI rising fast"
    elif rsi_change < -8:
        rsi_speed = "📉 RSI falling fast"

    # ===== MACD (MOST IMPORTANT) =====
    macd_indicator = MACD(
        close=df['close'],
        window_slow=26,
        window_fast=12,
        window_sign=9
    )

    df['macd'] = macd_indicator.macd()
    df['signal'] = macd_indicator.macd_signal()

    macd_buy = df['macd'].iloc[-1] > df['signal'].iloc[-1]
    macd_sell = df['macd'].iloc[-1] < df['signal'].iloc[-1]

    # ===== EMA TREND =====
    ema_short = EMAIndicator(close=df['close'], window=9).ema_indicator()
    ema_long = EMAIndicator(close=df['close'], window=21).ema_indicator()

    ema_buy = ema_short.iloc[-1] > ema_long.iloc[-1]
    ema_sell = ema_short.iloc[-1] < ema_long.iloc[-1]

    #################################

    buy_score = [rsi_buy, macd_buy, ema_buy].count(True)
    sell_score = [rsi_sell, macd_sell, ema_sell].count(True)

    level = "⏸ HOLD"
    alert = None

    # ⭐ შენი მთავარი სტრატეგია:
    # MACD + მინიმუმ ერთი ინდიკატორი

    if macd_buy and buy_score >= 2:
        level = "🔥 CONFIRMED BUY (MACD + confirmation)"
        alert = "buy"

    elif macd_sell and sell_score >= 2:
        level = "🚨 CONFIRMED SELL (MACD + confirmation)"
        alert = "sell"

    elif buy_score >= 2:
        level = "✅ STRONG BUY"

    elif sell_score >= 2:
        level = "❌ STRONG SELL"

    result = {
        "RSI": f"{'BUY' if rsi_buy else 'SELL' if rsi_sell else 'HOLD'} ({rsi_now:.2f})",
        "MACD": "BUY" if macd_buy else "SELL" if macd_sell else "HOLD",
        "EMA": "BUY" if ema_buy else "SELL" if ema_sell else "HOLD",
        "level": level,
        "alert": alert,
        "rsi_speed": rsi_speed
    }

    return result

##########################################

print("\n🚀 Ultimate Crypto Signal Bot Started...")
print("Monitoring DAILY charts every 10 minutes.\n")

while True:

    print(f"\n🕒 {pd.Timestamp.now()}\n")

    for symbol in symbols:

        try:
            df = fetch_data(symbol)
            result = analyze_signals(df)

            print(f"🔹 {symbol}")
            print(f"RSI: {result['RSI']} | MACD: {result['MACD']} | EMA: {result['EMA']}")

            if result['rsi_speed']:
                print(result['rsi_speed'])

            print(result['level'])
            print("--------------------------------------------------")

            # 🔊 SOUND ALERTS
            if result['alert'] == "buy":

                # HIGH POWER ALERT
                winsound.Beep(1400, 400)
                time.sleep(0.2)
                winsound.Beep(1200, 400)

            elif result['alert'] == "sell":

                # LOWER WARNING SOUND
                winsound.Beep(700, 400)
                time.sleep(0.2)
                winsound.Beep(500, 400)

        except Exception as e:
            print(f"Error with {symbol}: {e}")

    print("\n⌛ Sleeping 10 minutes...\n")
    time.sleep(600)  # 10 minutes

