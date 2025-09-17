import ccxt
import requests
import time
import pandas as pd

# ------ تنظیمات ------
API_KEY = ""      # در صورت نیاز برای بایننس (فعلاً خالی بذار)
API_SECRET = ""   # در صورت نیاز برای بایننس (فعلاً خالی بذار)

TELEGRAM_TOKEN = "توکن خودت اینجا"
CHAT_ID = "آیدی عددی خودت اینجا"

symbol = "BTC/USDT"
interval = '15m'  # تایم‌فریم: 15 دقیقه
rsi_period = 14
alert_rsi_high = 70
alert_rsi_low = 30

# ------ اتصال به صرافی ------
exchange = ccxt.binance()

def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": message}
    requests.post(url, data=data)

def calculate_rsi(data, period=14):
    delta = data['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

while True:
    try:
        ohlcv = exchange.fetch_ohlcv(symbol, interval, limit=100)
        df = pd.DataFrame(ohlcv, columns=['time','open','high','low','close','volume'])
        
        df['rsi'] = calculate_rsi(df, rsi_period)
        last_rsi = df['rsi'].iloc[-1]
        
        print(f"RSI: {last_rsi:.2f}")
        
        if last_rsi > alert_rsi_high:
            send_telegram_message(f"⚠️ RSI بالاست ({last_rsi:.2f}) - احتمال اشباع خرید!")
        elif last_rsi < alert_rsi_low:
            send_telegram_message(f"⚠️ RSI پایین است ({last_rsi:.2f}) - احتمال اشباع فروش!")

        time.sleep(60)  # هر ۱ دقیقه دوباره چک کن

    except Exception as e:
        print("Error:", e)
        time.sleep(60)
